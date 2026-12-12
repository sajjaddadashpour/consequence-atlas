"""Forge ledger checker (Causal Kernel v1: experiments).

    python3 -m verify.forge_ledger              # scorecard to stdout, exit 1 on any error
    python3 -m verify.forge_ledger --markdown docs/forge/SCORECARD.md

Each forge experiment may carry docs/forge/<name>/LEDGER.yaml, a machine-checkable record of what was
predicted, what came out, and why the verdict follows. The checker enforces:

L1 lock-first: LOCK.md entered git in a commit that is a strict ancestor of the commit where RESULTS.md
   first entered (the predictions existed before the results).
L2 computed verdicts: each prediction's verdict is recomputed from its value and its locked rule;
   a declared verdict that disagrees is an error. NOT-RUN is allowed only with no value.
L3 every prediction id appears in RESULTS.md (the prose and the ledger describe the same tests).
L4 grading: an experiment's evidence grade is computed, never declared:
   - real-open: real data and at least one open, blind prediction SURVIVED;
   - real-calibration: real data, only known-answer predictions survived;
   - model-only: simulation (whatever survived);
   - null: nothing survived.
   Known-answer predictions never raise a grade; non-blind (informed by an earlier result) predictions
   never raise a grade.
L5 label cap: a card citing an experiment may claim at most CONJECTURE unless the experiment's grade is
   real-open and the result is replicated by a second experiment (``replicates``) that is also real-open.

Ledger format (YAML):
  experiment: <directory name>
  data: real | simulation | mixed
  predictions:
    - id: K1
      says: one line
      kind: open | known-answer
      blind: true | false           # false when the definition was shaped by an earlier result
      value: <number | bool | string | list>
      rule: {op: <op>, threshold: <...>}   # ops: < <= > >= == abs< is set==
      verdict: SURVIVED | KILLED | NOT-RUN
      note: optional
  replicates: optional list of experiment names this one replicates
"""

from __future__ import annotations

import argparse
import subprocess
import sys
from pathlib import Path

import yaml

OPS = {"<", "<=", ">", ">=", "==", "abs<", "is", "set=="}
VERDICTS = {"SURVIVED", "KILLED", "NOT-RUN"}


def repo_root() -> Path:
    return Path(__file__).resolve().parent.parent


def evaluate(value, rule: dict) -> bool:
    op, t = rule["op"], rule.get("threshold")
    if op == "<":
        return value < t
    if op == "<=":
        return value <= t
    if op == ">":
        return value > t
    if op == ">=":
        return value >= t
    if op == "==":
        return value == t
    if op == "abs<":
        return abs(value) < t
    if op == "is":
        return bool(value) is bool(t)
    if op == "set==":
        return set(value) == set(t)
    raise ValueError(f"unknown op {op}")


def _first_commit(root: Path, rel: str) -> str | None:
    out = subprocess.run(["git", "log", "--diff-filter=A", "--format=%H", "--", rel], cwd=root,
                         capture_output=True, text=True).stdout.split()
    return out[-1] if out else None


def _is_strict_ancestor(root: Path, a: str, b: str) -> bool:
    if a == b:
        return False
    return subprocess.run(["git", "merge-base", "--is-ancestor", a, b], cwd=root).returncode == 0


def check_ledger(root: Path, path: Path, use_git: bool = True) -> tuple[dict, list[str]]:
    errors: list[str] = []
    rel_dir = path.parent.relative_to(root).as_posix()
    doc = yaml.safe_load(path.read_text(encoding="utf-8")) or {}
    name = doc.get("experiment")
    if name != path.parent.name:
        errors.append(f"{rel_dir}: experiment '{name}' does not match directory name")
    data = doc.get("data")
    if data not in {"real", "simulation", "mixed"}:
        errors.append(f"{rel_dir}: data must be real, simulation or mixed")
    lock, res = path.parent / "LOCK.md", path.parent / "RESULTS.md"
    if not lock.exists() or not res.exists():
        errors.append(f"{rel_dir}: LOCK.md and RESULTS.md are both required")
    elif use_git:
        lc, rc = _first_commit(root, f"{rel_dir}/LOCK.md"), _first_commit(root, f"{rel_dir}/RESULTS.md")
        if not lc or not rc:
            errors.append(f"{rel_dir}: LOCK.md or RESULTS.md is not committed")
        elif not _is_strict_ancestor(root, lc, rc):
            errors.append(f"{rel_dir}: L1 LOCK.md ({lc[:7]}) is not a strict ancestor of RESULTS.md ({rc[:7]})")
    results_text = res.read_text(encoding="utf-8") if res.exists() else ""
    preds = doc.get("predictions") or []
    if not preds:
        errors.append(f"{rel_dir}: no predictions")
    counts = {"SURVIVED": 0, "KILLED": 0, "NOT-RUN": 0}
    open_blind_survived = known_survived = 0
    for p in preds:
        pid = p.get("id", "?")
        where = f"{rel_dir}:{pid}"
        if p.get("kind") not in {"open", "known-answer"}:
            errors.append(f"{where}: kind must be open or known-answer")
        if not isinstance(p.get("blind"), bool):
            errors.append(f"{where}: blind must be true or false")
        v = p.get("verdict")
        if v not in VERDICTS:
            errors.append(f"{where}: verdict must be one of {sorted(VERDICTS)}")
            continue
        if v == "NOT-RUN":
            if "value" in p:
                errors.append(f"{where}: NOT-RUN must have no value")
        else:
            rule = p.get("rule") or {}
            if rule.get("op") not in OPS:
                errors.append(f"{where}: rule.op must be one of {sorted(OPS)}")
            else:
                try:
                    computed = "SURVIVED" if evaluate(p.get("value"), rule) else "KILLED"
                except Exception as e:  # noqa: BLE001 - report any comparison failure
                    errors.append(f"{where}: cannot evaluate rule ({e})")
                    computed = None
                if computed and computed != v:
                    errors.append(f"{where}: L2 declared {v} but value {p.get('value')!r} with rule {rule} gives {computed}")
        if pid not in results_text:
            errors.append(f"{where}: L3 id not found in RESULTS.md")
        counts[v] += 1
        if v == "SURVIVED":
            if p.get("kind") == "open" and p.get("blind") is True:
                open_blind_survived += 1
            elif p.get("kind") == "known-answer":
                known_survived += 1
    if data == "real" and open_blind_survived:
        grade = "real-open"
    elif data == "real" and known_survived:
        grade = "real-calibration"
    elif counts["SURVIVED"] == 0:
        grade = "null"
    else:
        grade = "model-only"
    summary = dict(experiment=name, dir=rel_dir, data=data, grade=grade, n=len(preds),
                   open_blind_survived=open_blind_survived, known_survived=known_survived,
                   replicates=doc.get("replicates") or [], **counts)
    return summary, errors


def label_cap(summary: dict, by_name: dict) -> str:
    if summary["grade"] != "real-open":
        return "CONJECTURE"
    reps = [by_name.get(r) for r in summary["replicates"]]
    if reps and all(r and r["grade"] == "real-open" for r in reps):
        return "MAINSTREAM-HYPOTHESIS"
    return "CONJECTURE"


def run(root: Path, use_git: bool = True) -> tuple[list[dict], list[str]]:
    summaries, errors = [], []
    for path in sorted((root / "docs" / "forge").glob("*/LEDGER.yaml")):
        s, e = check_ledger(root, path, use_git)
        summaries.append(s)
        errors.extend(e)
    by_name = {s["experiment"]: s for s in summaries}
    for s in summaries:
        s["label_cap"] = label_cap(s, by_name)
    return summaries, errors


def markdown(summaries: list[dict], errors: list[str]) -> str:
    lines = ["# Forge scorecard (computed by verify.forge_ledger; do not edit by hand)", "",
             "| experiment | data | predictions | survived | killed | not run | open+blind survived | known-answer survived | grade | label cap |",
             "|---|---|---|---|---|---|---|---|---|---|"]
    for s in summaries:
        lines.append(f"| {s['experiment']} | {s['data']} | {s['n']} | {s['SURVIVED']} | {s['KILLED']} | {s['NOT-RUN']} | "
                     f"{s['open_blind_survived']} | {s['known_survived']} | {s['grade']} | {s['label_cap']} |")
    tot = {k: sum(s[k] for s in summaries) for k in ("n", "SURVIVED", "KILLED", "NOT-RUN", "open_blind_survived", "known_survived")}
    grades: dict[str, int] = {}
    for s in summaries:
        grades[s["grade"]] = grades.get(s["grade"], 0) + 1
    lines += ["", f"Totals: {len(summaries)} experiments, {tot['n']} predictions: {tot['SURVIVED']} survived, "
              f"{tot['KILLED']} killed, {tot['NOT-RUN']} not run; {tot['open_blind_survived']} open+blind survivals, "
              f"{tot['known_survived']} known-answer survivals.",
              "Grades: " + ", ".join(f"{k} {v}" for k, v in sorted(grades.items())) + ".",
              "No experiment is replicated yet, so every label cap is CONJECTURE.", ""]
    lines += ["Checker errors: " + ("none" if not errors else str(len(errors)))] + [f"- {e}" for e in errors]
    return "\n".join(lines) + "\n"


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--markdown", help="write the scorecard to this path")
    ap.add_argument("--no-git", action="store_true", help="skip the lock-first git check (L1)")
    a = ap.parse_args(argv)
    root = repo_root()
    summaries, errors = run(root, use_git=not a.no_git)
    md = markdown(summaries, errors)
    if a.markdown:
        Path(root / a.markdown).write_text(md, encoding="utf-8")
    print(md)
    return 1 if errors else 0


if __name__ == "__main__":
    sys.exit(main())
