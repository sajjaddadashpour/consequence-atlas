"""Forge ledger checker (Causal Kernel v1: experiments). Round 2 of Board item 0081.

    python3 -m verify.forge_ledger              # scorecard to stdout, exit 1 on any error
    python3 -m verify.forge_ledger --markdown docs/forge/SCORECARD.md

Each forge experiment may carry docs/forge/<name>/LEDGER.yaml, a machine-checkable record of what was
predicted, what came out, and why the verdict follows. The checker enforces:

L1 lock-first, from git history (needs full history: a shallow clone is reported as "L1 not evaluated",
   never as a pass; merge forge branches with merge commits or rebase, never squash):
   - lock_commit is the commit whose LOCK.md the predictions are read from; its LOCK.md blob has the
     recorded lock_sha256; it is a strict ancestor of the commit where RESULTS.md first entered;
   - LOCK.md is unchanged from lock_commit to the first RESULTS commit and to the working tree (no edit
     after results; corrections go in CORRECTIONS.md);
   - a prediction whose id is not in the FIRST committed LOCK.md came from an addendum: it is reported,
     and it never raises a grade.
L1b the ledger is bound to the lock: every prediction id (or its lock_id) appears in LOCK.md at
   lock_commit, and a numeric threshold appears as a number in that prediction's passage of the lock
   (or the literal text threshold_in_lock does). Every id-like token in LOCK.md (K1, S3, ...) is a
   ledger prediction, listed under report_only with a reason, or listed under not_ids (gene names etc).
   Prediction ids are unique.
L2 computed verdicts: SURVIVED or KILLED is recomputed from the value and the rule, with type-strict
   comparisons (numbers must be numbers, `is` needs booleans, NaN is an error). NOT-RUN has no value.
   INVALID (the run or the estimator failed) and UNINFORMATIVE (the test could not have failed, or the
   result is inside noise) need a note; neither counts as survived or killed. A null prediction (op abs<)
   may be SURVIVED only if its ci lies inside the band; otherwise it is UNINFORMATIVE.
L3 every prediction id appears in RESULTS.md as a whole token.
L4 grading is computed, never declared. Only "graded" predictions count: SURVIVED or KILLED, not a
   duplicate (equivalent_to), after review flags. A qualifying survivor is SURVIVED, kind open (not
   known-answer, not derived), blind, not from an addendum, on real data, and, if it carries a p-value,
   passes Holm at 0.05 over the experiment's family (every graded open non-derived prediction; one with
   no p-value counts as p = 1 if killed). Grades:
   - real-open: the experiment's locked primary (named `primary` in the ledger and called primary in its
     LOCK passage) is a qualifying survivor;
   - real-exploratory: some qualifying survivor, but no locked primary survived;
   - real-calibration: no qualifying survivor; a blind known-answer prediction on real data survived;
   - real-informed: real-data survivors exist, but all are non-blind or from an addendum;
   - model-only: survivors only in simulation or derived predictions;
   - null: graded predictions exist and none survived;
   - not-tested: nothing graded (all not run, invalid or uninformative).
   review_flags may only lower a prediction (open -> known-answer or derived, blind -> false,
   SURVIVED -> UNINFORMATIVE or INVALID); a flag that would raise one is an error.
L5 label cap: a card citing a forge experiment may claim at most CONJECTURE. Forge runs never raise a cap
   above CONJECTURE, replicated or not (standing in the literature is not minted by internal runs).
   v1.3 reads atlas cards that cite docs/forge/<name>; citations are untyped text, so this is a warning,
   not enforced, until citations are typed.

Ledger format (YAML):
  experiment: <directory name>
  data: real | simulation | mixed          # mixed: every prediction states its own data
  lock_commit: <40-char sha>
  lock_sha256: <hex sha256 of LOCK.md at lock_commit>
  primary: <id>                            # optional; must be called primary in the lock
  report_only: {C4: "why"}                 # lock ids that are not graded
  not_ids: [TP53, LZ76]                    # id-like tokens in the lock that are not predictions
  review_flags: [{id: B1, by: philosopher, set: {kind: known-answer}, why: "..."}]
  predictions:
    - id: K1
      lock_id: K1                          # optional, when the lock names it differently
      says: one line
      kind: open | known-answer | derived  # derived: a model's consequence or mathematics, no new observation
      blind: true | false                  # false when the definition was shaped by an earlier result
      data: real | simulation              # optional, default from the experiment
      value: <number | bool | list>
      value_from: {file:, path:} | {file:, column:, where:, agg:}
      rule: {op: <op>, threshold: <...>}   # ops: < <= > >= == abs< is set==
      threshold_in_lock: optional literal text
      p_value: optional number, with sided: one | two
      ci: [lo, hi]                         # required for a surviving abs< prediction
      equivalent_to: optional id           # the same test as another prediction; counted once
      verdict: SURVIVED | KILLED | NOT-RUN | INVALID | UNINFORMATIVE
      note: optional (required for INVALID and UNINFORMATIVE)
  replicates: optional list of experiment names (reported only)
"""

from __future__ import annotations

import argparse
import csv
import hashlib
import json
import math
import re
import subprocess
import sys
from pathlib import Path

import yaml

OPS = {"<", "<=", ">", ">=", "==", "abs<", "is", "set=="}
VERDICTS = {"SURVIVED", "KILLED", "NOT-RUN", "INVALID", "UNINFORMATIVE"}
KINDS = {"open", "known-answer", "derived"}
ID_TOKEN = re.compile(r"\b[A-Z]{1,3}[0-9]+(?:_[A-Za-z]+)?\b")
NUMBER = re.compile(r"(?<![A-Za-z0-9_.])[-+]?(?:\d+\.\d*|\.\d+|\d+)(?:[eE][-+]?\d+)?")
SHA = re.compile(r"^[0-9a-f]{40}$")
# A flag may only move a prediction down these orders.
LOWER = {"kind": {"open": {"known-answer", "derived"}, "known-answer": {"derived"}, "derived": set()},
         "blind": {True: {False}, False: set()},
         "verdict": {"SURVIVED": {"UNINFORMATIVE", "INVALID"}, "KILLED": {"INVALID"}, "NOT-RUN": set(),
                     "INVALID": set(), "UNINFORMATIVE": {"INVALID"}}}


def repo_root() -> Path:
    return Path(__file__).resolve().parent.parent


def _real(x) -> bool:
    return isinstance(x, (int, float)) and not isinstance(x, bool)


def evaluate(value, rule: dict) -> bool:
    """Type-strict: numeric ops need real numbers (not booleans, not NaN); `is` needs booleans."""
    op, t = rule["op"], rule.get("threshold")
    if op == "is":
        if not isinstance(value, bool) or not isinstance(t, bool):
            raise TypeError(f"'is' needs booleans, got {value!r} and {t!r}")
        return value is t
    if op == "set==":
        if not isinstance(value, list) or not isinstance(t, list):
            raise TypeError("'set==' needs lists")
        return set(value) == set(t)
    if op not in OPS:
        raise ValueError(f"unknown op {op}")
    if op == "==" and isinstance(value, str) and isinstance(t, str):
        return value == t
    if not _real(value) or not _real(t):
        raise TypeError(f"'{op}' needs numbers, got {value!r} and {t!r}")
    if math.isnan(value) or math.isnan(t):
        raise ValueError("NaN cannot be compared")
    return {"<": value < t, "<=": value <= t, ">": value > t, ">=": value >= t, "==": value == t,
            "abs<": abs(value) < t}[op]


def read_value(exp_dir: Path, spec: dict):
    """v1.1: read a prediction's value from an output file in the experiment directory.

    JSON: {file: x.json, path: a.b.c}  (dotted keys; integers index lists)
    CSV:  {file: x.csv, column: col, where: {col2: val}, agg: mean|median|max|min|count|first}
    """
    f = exp_dir / spec["file"]
    if f.suffix == ".json":
        cur = json.loads(f.read_text(encoding="utf-8"))
        for key in str(spec["path"]).split("."):
            cur = cur[int(key)] if isinstance(cur, list) else cur[key]
        return cur
    rows = list(csv.DictReader(f.open(encoding="utf-8")))
    for k, v in (spec.get("where") or {}).items():
        rows = [r for r in rows if str(r.get(k)) == str(v)]
    vals = [float(r[spec["column"]]) for r in rows if r.get(spec["column"]) not in (None, "")]
    agg = spec.get("agg", "first")
    if agg == "count":
        return len(vals)
    if not vals:
        raise ValueError("no rows matched")
    if agg == "first":
        return vals[0]
    vals.sort()
    if agg == "mean":
        return sum(vals) / len(vals)
    if agg == "median":
        n = len(vals)
        return vals[n // 2] if n % 2 else (vals[n // 2 - 1] + vals[n // 2]) / 2
    if agg == "max":
        return vals[-1]
    if agg == "min":
        return vals[0]
    raise ValueError(f"unknown agg {agg}")


def _close(a, b, tol=1e-3) -> bool:
    if not _real(a) or not _real(b):
        return a == b and type(a) is type(b)
    return abs(a - b) <= tol * max(1.0, abs(a), abs(b))


# ---- git -------------------------------------------------------------------------------------------

def _git(root: Path, *args: str) -> subprocess.CompletedProcess:
    return subprocess.run(["git", *args], cwd=root, capture_output=True, text=True)


def is_shallow(root: Path) -> bool:
    return _git(root, "rev-parse", "--is-shallow-repository").stdout.strip() == "true"


def _first_commit(root: Path, rel: str, follow: bool = False) -> str | None:
    """The commit where `rel` first entered. RESULTS.md is followed through renames (earliest = strict);
    LOCK.md is not (a renamed lock dates from the rename, which can only make L1 stricter)."""
    args = ["log", *(["--follow"] if follow else []), "--diff-filter=A", "--format=%H", "--", rel]
    out = _git(root, *args).stdout.split()
    return out[-1] if out else None


def _is_ancestor(root: Path, a: str, b: str) -> bool:
    return _git(root, "merge-base", "--is-ancestor", a, b).returncode == 0


def _is_strict_ancestor(root: Path, a: str, b: str) -> bool:
    return a != b and _is_ancestor(root, a, b)


def _show(root: Path, commit: str, rel: str) -> bytes | None:
    p = subprocess.run(["git", "show", f"{commit}:{rel}"], cwd=root, capture_output=True)
    return p.stdout if p.returncode == 0 else None


# ---- lock binding ----------------------------------------------------------------------------------

def _tokens(text: str) -> set[str]:
    return set(ID_TOKEN.findall(text))


def lock_passages(lock: str, lid: str, all_ids: set[str]) -> list[str]:
    """Every passage of the lock that names prediction `lid`: from a line naming it, up to (not including)
    the next blank line or line naming a different prediction id, at most 8 lines. Empty if absent."""
    lines = lock.splitlines()
    pat = re.compile(rf"\b{re.escape(lid)}\b")
    found = []
    for i, line in enumerate(lines):
        if pat.search(line):
            out = [line]
            for nxt in lines[i + 1:i + 8]:
                if any(re.search(rf"\b{re.escape(o)}\b", nxt) for o in all_ids if o != lid) or not nxt.strip():
                    break
                out.append(nxt)
            found.append("\n".join(out))
    return found


def _numbers(text: str) -> list[float]:
    out = []
    for m in NUMBER.findall(text.replace("−", "-")):
        try:
            out.append(float(m))
        except ValueError:
            pass
    return out


def threshold_in(passage: str, t) -> bool:
    nums = _numbers(passage)
    cands = {float(t), -float(t)}
    if abs(t) <= 1:
        cands |= {float(t) * 100, -float(t) * 100}  # 0.3 written as 30%
    return any(abs(n - c) <= 1e-9 * max(1.0, abs(c)) for n in nums for c in cands)


# ---- the checker -----------------------------------------------------------------------------------

def holm(pvals: list, alpha: float = 0.05) -> list:
    """Holm step-down. pvals: [(where, p, verdict)]. Returns [(where, p, adjusted, passes, verdict)]."""
    order = sorted(pvals, key=lambda t: t[1])
    m, out, running = len(order), [], 0.0
    for i, (where, p, verdict) in enumerate(order):
        running = max(running, min(1.0, (m - i) * p))
        out.append((where, p, running, running < alpha, verdict))
    return out


def _apply_flags(doc: dict, preds: list, rel_dir: str, errors: list[str]) -> dict[str, list[str]]:
    by_id = {str(p.get("id")): p for p in preds}
    applied: dict[str, list[str]] = {}
    for fl in doc.get("review_flags") or []:
        pid, sets = str(fl.get("id")), fl.get("set") or {}
        p = by_id.get(pid)
        if p is None or not fl.get("by") or not fl.get("why"):
            errors.append(f"{rel_dir}: review flag {fl!r} needs an existing id, by and why")
            continue
        for k, v in sets.items():
            cur = p.get(f"_eff_{k}", p.get(k))
            if k not in LOWER or v not in LOWER[k].get(cur, set()):
                errors.append(f"{rel_dir}:{pid}: review flag may only lower a prediction; {k} {cur!r} -> {v!r} is not lower")
                continue
            p[f"_eff_{k}"] = v
            applied.setdefault(pid, []).append(f"{k}={v} ({fl['by']})")
    return applied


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
    preds = doc.get("predictions") or []
    if not preds:
        errors.append(f"{rel_dir}: no predictions")
    ids = [str(p.get("id")) for p in preds]
    for dup in sorted({i for i in ids if ids.count(i) > 1}):
        errors.append(f"{rel_dir}: prediction id {dup} is used more than once")
    lock_ids = {str(p.get("lock_id", p.get("id"))) for p in preds}
    report_only = doc.get("report_only") or {}
    not_ids = {str(x) for x in doc.get("not_ids") or []}

    lockf, resf = path.parent / "LOCK.md", path.parent / "RESULTS.md"
    lock_text, first_lock_text, l1 = None, None, "not evaluated"
    if not lockf.exists() or not resf.exists():
        errors.append(f"{rel_dir}: LOCK.md and RESULTS.md are both required")
    elif use_git:
        lc0, rc = _first_commit(root, f"{rel_dir}/LOCK.md"), _first_commit(root, f"{rel_dir}/RESULTS.md", follow=True)
        lk = str(doc.get("lock_commit") or "")
        if not lc0 or not rc:
            errors.append(f"{rel_dir}: LOCK.md or RESULTS.md is not committed")
        elif not SHA.match(lk):
            errors.append(f"{rel_dir}: L1 lock_commit must be a full 40-character sha")
        else:
            blob = _show(root, lk, f"{rel_dir}/LOCK.md")
            if blob is None:
                errors.append(f"{rel_dir}: L1 LOCK.md does not exist at lock_commit {lk[:7]}")
            else:
                lock_text = blob.decode("utf-8")
                first_lock_text = (_show(root, lc0, f"{rel_dir}/LOCK.md") or b"").decode("utf-8")
                if hashlib.sha256(blob).hexdigest() != doc.get("lock_sha256"):
                    errors.append(f"{rel_dir}: L1 lock_sha256 does not match LOCK.md at {lk[:7]}")
                if not _is_ancestor(root, lc0, lk):
                    errors.append(f"{rel_dir}: L1 lock_commit {lk[:7]} is not on or after LOCK.md's first commit")
                if not _is_strict_ancestor(root, lk, rc):
                    errors.append(f"{rel_dir}: L1 lock_commit {lk[:7]} is not a strict ancestor of RESULTS.md ({rc[:7]})")
                if _show(root, rc, f"{rel_dir}/LOCK.md") != blob:
                    errors.append(f"{rel_dir}: L1 LOCK.md changed between lock_commit {lk[:7]} and RESULTS.md ({rc[:7]})")
                if lockf.read_bytes() != blob:
                    errors.append(f"{rel_dir}: L1 LOCK.md was edited after lock_commit {lk[:7]} (put corrections in CORRECTIONS.md)")
                l1 = "ok"
    results_text = resf.read_text(encoding="utf-8") if resf.exists() else ""

    if lock_text is not None:
        for tok in sorted(_tokens(lock_text) - lock_ids - set(report_only) - not_ids):
            errors.append(f"{rel_dir}: L1b lock names {tok}, which is not a ledger prediction, report_only or not_ids")
        for tok in sorted((set(report_only) | not_ids) - _tokens(lock_text)):
            errors.append(f"{rel_dir}: L1b {tok} is listed as report_only/not_ids but the lock does not name it")

    flags = _apply_flags(doc, preds, rel_dir, errors)
    counts = {v: 0 for v in VERDICTS}
    machine_read = 0
    family: list = []
    rows = []
    for p in preds:
        pid = str(p.get("id", "?"))
        where = f"{rel_dir}:{pid}"
        kind, blind, v = p.get("kind"), p.get("blind"), p.get("verdict")
        pdata = p.get("data", data if data != "mixed" else None)
        if kind not in KINDS:
            errors.append(f"{where}: kind must be one of {sorted(KINDS)}")
        if not isinstance(blind, bool):
            errors.append(f"{where}: blind must be true or false")
        if pdata not in {"real", "simulation"}:
            errors.append(f"{where}: data must be real or simulation (a mixed experiment states it per prediction)")
        if v not in VERDICTS:
            errors.append(f"{where}: verdict must be one of {sorted(VERDICTS)}")
            continue
        addendum = False
        if lock_text is not None:
            lid = str(p.get("lock_id", pid))
            passages = lock_passages(lock_text, lid, lock_ids)
            passage = "\n".join(passages)
            if not passages:
                errors.append(f"{where}: L1b id {lid} is not in LOCK.md at lock_commit")
            else:
                addendum = not re.search(rf"\b{re.escape(lid)}\b", first_lock_text or "")
                t = (p.get("rule") or {}).get("threshold")
                if p.get("threshold_in_lock"):
                    if not any(str(p["threshold_in_lock"]) in x for x in passages):
                        errors.append(f"{where}: L1b threshold_in_lock {p['threshold_in_lock']!r} is not in the lock passage for {lid}")
                elif _real(t) and v in {"SURVIVED", "KILLED"} and not any(threshold_in(x, t) for x in passages):
                    errors.append(f"{where}: L1b threshold {t} does not appear in the lock passage for {lid}")
                if str(doc.get("primary")) == pid and "primary" not in passage.lower():
                    errors.append(f"{where}: L1b primary is not called primary in the lock")
        if "value_from" in p and v not in {"NOT-RUN"}:
            try:
                got = read_value(path.parent, p["value_from"])
                machine_read += 1
                if "value" not in p:
                    p["value"] = got
                elif not _close(p["value"], got):
                    errors.append(f"{where}: v1.1 transcribed value {p['value']!r} differs from file value {got!r}")
            except Exception as e:  # noqa: BLE001
                errors.append(f"{where}: v1.1 cannot read value_from ({e})")
        if "p_value" in p:
            if not _real(p["p_value"]) or not 0 <= p["p_value"] <= 1:
                errors.append(f"{where}: p_value must be a number in [0, 1]")
            if p.get("sided") not in {"one", "two"}:
                errors.append(f"{where}: a p_value needs sided: one or two")
        if v == "NOT-RUN":
            if "value" in p:
                errors.append(f"{where}: NOT-RUN must have no value")
        elif v in {"INVALID", "UNINFORMATIVE"}:
            if not p.get("note"):
                errors.append(f"{where}: {v} needs a note saying why")
        else:
            rule = p.get("rule") or {}
            if rule.get("op") not in OPS:
                errors.append(f"{where}: rule.op must be one of {sorted(OPS)}")
            else:
                try:
                    computed = "SURVIVED" if evaluate(p.get("value"), rule) else "KILLED"
                except Exception as e:  # noqa: BLE001 - report any comparison failure
                    errors.append(f"{where}: L2 cannot evaluate rule ({e})")
                    computed = None
                if computed and computed != v:
                    errors.append(f"{where}: L2 declared {v} but value {p.get('value')!r} with rule {rule} gives {computed}")
                if computed == "SURVIVED" and rule["op"] == "abs<":
                    ci, t = p.get("ci"), rule.get("threshold")
                    if not (isinstance(ci, list) and len(ci) == 2 and all(_real(c) for c in ci)):
                        errors.append(f"{where}: L2 a surviving null prediction (abs<) needs ci: [lo, hi]")
                    elif not (-t < ci[0] and ci[1] < t):
                        errors.append(f"{where}: L2 null prediction not shown: ci {ci} crosses +/-{t}; record it UNINFORMATIVE")
        if not re.search(rf"(?<![A-Za-z0-9_]){re.escape(pid)}(?![A-Za-z0-9_])", results_text):
            errors.append(f"{where}: L3 id not found in RESULTS.md")
        counts[v] += 1
        eff_v = p.get("_eff_verdict", v)
        eff_kind = p.get("_eff_kind", kind)
        eff_blind = p.get("_eff_blind", blind)
        dup = p.get("equivalent_to")
        if dup is not None and str(dup) not in ids:
            errors.append(f"{where}: equivalent_to {dup} is not a prediction here")
        graded = eff_v in {"SURVIVED", "KILLED"} and dup is None
        row = dict(id=pid, where=where, verdict=eff_v, kind=eff_kind, blind=eff_blind, data=pdata,
                   addendum=addendum, graded=graded, p=p.get("p_value"), flags=flags.get(pid, []))
        rows.append(row)
        if graded and eff_kind == "open":
            family.append(row)

    fam_p = [(r["where"], float(r["p"]) if _real(r["p"]) else (1.0 if r["verdict"] == "KILLED" else 0.0), r["verdict"])
             for r in family]
    adj = {w: (a, ok) for w, _, a, ok, _ in holm(fam_p)} if fam_p else {}
    holm_rows = [(r["where"], r["p"], adj[r["where"]][0], adj[r["where"]][1], r["verdict"]) for r in family if _real(r["p"])]

    def qualifies(r) -> bool:
        if not (r["graded"] and r["verdict"] == "SURVIVED" and r["kind"] == "open" and r["blind"] is True
                and not r["addendum"] and r["data"] == "real"):
            return False
        return not _real(r["p"]) or adj[r["where"]][1]

    graded = [r for r in rows if r["graded"]]
    surv = [r for r in graded if r["verdict"] == "SURVIVED"]
    q = [r for r in rows if qualifies(r)]
    primary = doc.get("primary")
    if primary is not None and str(primary) not in ids:
        errors.append(f"{rel_dir}: primary {primary} is not a prediction here")
    if any(r["id"] == str(primary) for r in q):
        grade = "real-open"
    elif q:
        grade = "real-exploratory"
    elif any(r["kind"] == "known-answer" and r["blind"] is True and r["data"] == "real" for r in surv):
        grade = "real-calibration"
    elif any(r["data"] == "real" and r["kind"] != "derived" for r in surv):
        grade = "real-informed"
    elif surv:
        grade = "model-only"
    elif graded:
        grade = "null"
    else:
        grade = "not-tested"
    summary = dict(experiment=name, dir=rel_dir, data=data, grade=grade, n=len(preds), l1=l1,
                   graded=len(graded), graded_survived=len(surv), qualifying=len(q),
                   qualifying_ids=[r["id"] for r in q], open_family=len(family),
                   known_survived=sum(1 for r in surv if r["kind"] == "known-answer" and r["blind"] is True),
                   addenda=[r["id"] for r in rows if r["addendum"]], flags=flags,
                   replicates=doc.get("replicates") or [], machine_read=machine_read, holm=holm_rows, **counts)
    return summary, errors


def label_cap(summary: dict, by_name: dict) -> str:
    """L5: a forge run never raises a label above CONJECTURE, replicated or not."""
    return "CONJECTURE"


def run(root: Path, use_git: bool = True) -> tuple[list[dict], list[str]]:
    summaries, errors = [], []
    if use_git and is_shallow(root):
        errors.append("L1 not evaluated: this is a shallow clone, so LOCK/RESULTS history is unavailable "
                      "(fetch full history, e.g. actions/checkout fetch-depth: 0, or run with --no-git)")
        use_git = False
    for path in sorted((root / "docs" / "forge").glob("*/LEDGER.yaml")):
        s, e = check_ledger(root, path, use_git)
        summaries.append(s)
        errors.extend(e)
    by_name = {s["experiment"]: s for s in summaries}
    for s in summaries:
        s["label_cap"] = label_cap(s, by_name)
    return summaries, errors


STRENGTH_ORDER = ["ANALOGY-ONLY", "CONJECTURE", "MAINSTREAM-HYPOTHESIS", "ESTABLISHED"]


def card_caps(root: Path, by_name: dict) -> list[str]:
    """v1.3: an atlas card whose text cites docs/forge/<experiment> may not be labelled above that experiment's cap."""
    problems = []
    pat = re.compile(r"docs/forge/([A-Za-z0-9._-]+)")
    for f in sorted((root / "atlas").rglob("*.yaml")):
        text = f.read_text(encoding="utf-8")
        cited = {m.group(1).rstrip(".,;") for m in pat.finditer(text)}
        cited |= {f"{base}{suf}" for base in re.findall(r"docs/forge/(claude-[a-z-]+)-v1, -v2", text) for suf in ("-v1", "-v2")}
        cited = {c for c in cited if c in by_name}
        if not cited:
            continue
        label = (yaml.safe_load(text) or {}).get("label")
        if label not in STRENGTH_ORDER:
            continue
        cap = min((by_name[c]["label_cap"] for c in cited), key=STRENGTH_ORDER.index)
        if STRENGTH_ORDER.index(label) > STRENGTH_ORDER.index(cap):
            problems.append(f"{f.relative_to(root)}: v1.3 label {label} exceeds the cap {cap} of cited forge experiment(s) {sorted(cited)}")
    return problems


def markdown(summaries: list[dict], errors: list[str], card_problems: list[str] | None = None) -> str:
    lines = ["# Forge scorecard (computed by verify.forge_ledger; do not edit by hand)", "",
             "Grades and rules: docs/forge/LEDGER.md. \"Qualifying\" = open, blind, not an addendum, real data, "
             "informative, and passing Holm over the experiment's open family when it has a p-value.", "",
             "| experiment | data | predictions | survived | killed | not run | invalid | uninformative | "
             "graded survived / graded | qualifying survivors / open family | blind known-answer survived | grade | label cap |",
             "|---|---|---|---|---|---|---|---|---|---|---|---|---|"]
    for s in summaries:
        qi = f" ({', '.join(s['qualifying_ids'])})" if s["qualifying_ids"] else ""
        lines.append(f"| {s['experiment']} | {s['data']} | {s['n']} | {s['SURVIVED']} | {s['KILLED']} | {s['NOT-RUN']} | "
                     f"{s['INVALID']} | {s['UNINFORMATIVE']} | {s['graded_survived']} / {s['graded']} | "
                     f"{s['qualifying']} / {s['open_family']}{qi} | {s['known_survived']} | {s['grade']} | {s['label_cap']} |")
    keys = ("n", "SURVIVED", "KILLED", "NOT-RUN", "INVALID", "UNINFORMATIVE", "graded", "graded_survived", "qualifying", "open_family")
    tot = {k: sum(s[k] for s in summaries) for k in keys}
    grades: dict[str, int] = {}
    for s in summaries:
        grades[s["grade"]] = grades.get(s["grade"], 0) + 1
    lines += ["", f"Totals: {len(summaries)} experiments, {tot['n']} predictions as declared: {tot['SURVIVED']} survived, "
              f"{tot['KILLED']} killed, {tot['NOT-RUN']} not run, {tot['INVALID']} invalid, {tot['UNINFORMATIVE']} uninformative. "
              f"After review flags and de-duplication: {tot['graded_survived']} of {tot['graded']} graded predictions survived; "
              f"{tot['qualifying']} of {tot['open_family']} open graded predictions are qualifying survivors.",
              "Grades: " + ", ".join(f"{k} {v}" for k, v in sorted(grades.items())) + ".",
              "Label caps: forge runs never raise a cap above CONJECTURE (L5).", ""]
    flagged = [(s["experiment"], pid, f) for s in summaries for pid, fs in s["flags"].items() for f in fs]
    if flagged:
        lines += ["## Review flags applied (they can only lower a prediction)", ""]
        lines += [f"- {e}:{pid}: {f}" for e, pid, f in flagged] + [""]
    add = [(s["experiment"], a) for s in summaries for a in s["addenda"]]
    if add:
        lines += ["Predictions from a lock addendum (not in the first LOCK.md; never raise a grade): "
                  + ", ".join(f"{e}:{a}" for e, a in add) + ".", ""]
    allh = [t for s in summaries for t in s["holm"]]
    if allh:
        lines += ["## Multiple comparisons (Holm within each experiment's open family; a killed prediction with no p-value counts as p = 1)", "",
                  "| prediction | p | Holm-adjusted p | passes at 0.05 | verdict |", "|---|---|---|---|---|"]
        lines += [f"| {w} | {p:.4g} | {a:.4g} | {'yes' if ok else 'NO'} | {v} |" for w, p, a, ok, v in allh]
        lines.append("")
    mr = sum(s.get("machine_read", 0) for s in summaries)
    lines += [f"v1.1 values read from output files: {mr} of {tot['n']} predictions (the rest are transcribed).", ""]
    if card_problems is not None:
        lines += ["v1.3 atlas cards citing forge experiments (warning only, not enforced until citations are typed): "
                  + ("all within their caps." if not card_problems else f"{len(card_problems)} WARNING(S)."),
                  *[f"- {c}" for c in card_problems], ""]
    lines += ["Checker errors: " + ("none" if not errors else str(len(errors)))] + [f"- {e}" for e in errors]
    return "\n".join(lines) + "\n"


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--markdown", help="write the scorecard to this path")
    ap.add_argument("--no-git", action="store_true", help="skip the git checks (L1, L1b); reported as not evaluated")
    a = ap.parse_args(argv)
    root = repo_root()
    summaries, errors = run(root, use_git=not a.no_git)
    cards = card_caps(root, {s["experiment"]: s for s in summaries})
    md = markdown(summaries, errors, cards)
    if a.markdown:
        Path(root / a.markdown).write_text(md, encoding="utf-8")
    print(md)
    return 1 if errors else 0


if __name__ == "__main__":
    sys.exit(main())
