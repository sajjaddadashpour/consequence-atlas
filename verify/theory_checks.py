"""Check my theory: reviewed verdicts on theories that people send in.

A theory sent in is kept private until it is reviewed. After review, and only when its author
agreed to publish, it becomes one record in ``theory-checks/verdicts/``. The site lists those
records newest reviewed first (site/templates/checks.html).

These records are a separate list from the atlas's own attempts (``atlas/attempts/``). A verdict
here never raises any label in the atlas. Joining the atlas is a separate step, through
INTAKE.md, at CONJECTURE.

    python3 -m verify.theory_checks check                 # validate every published record
    python3 -m verify.theory_checks draft SUBMISSION.yaml # bench screen + similar atlas entries
    python3 -m verify.theory_checks finalize RECORD.yaml  # set the combined verdict, then validate
    python3 -m verify.theory_checks pull --out DIR        # new theories from the intake -> submissions
    python3 -m verify.theory_checks mark RECEIPT STATUS   # reviewing, published or declined

No command here calls a paid model. Only ``pull`` and ``mark`` reach a network service: the
atlas's own intake. Reviewers write their verdicts into the draft by hand or through their own
subscriptions; ``finalize`` only combines them.
"""

from __future__ import annotations

import argparse
import re
import sys
from datetime import datetime, timezone
from pathlib import Path

import yaml

ROOT = Path(__file__).resolve().parents[1]
CHECKS_DIR = ROOT / "theory-checks"
VERDICTS_DIR = CHECKS_DIR / "verdicts"
ATTEMPTS_DIR = ROOT / "atlas" / "attempts"

if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from bench import core  # noqa: E402

VERDICTS = ("ruled-out", "not-testable-yet", "worth-testing")
COMBINED = VERDICTS + ("reviewers-disagree",)
AREAS = tuple(core.SECTORS) + ("other",)
BENCH_RESULTS = ("FAILS", "SURVIVES-SO-FAR", "PASSES-ALL-HARD", "INCOHERENT", "NOT-RUN")

ID_RE = re.compile(r"^tc\.\d{4}-\d{2}-\d{2}\.[a-z0-9][a-z0-9-]{0,40}$")
SOURCE_RE = re.compile(r"^(doi:10\.\S+|arxiv:\S+|https://\S+)$")
STATEMENT_MAX = 3000
TITLE_MAX = 140
NAME_MAX = 60

TOP_KEYS = {
    "id", "title", "name_to_show", "submitted", "reviewed", "statement", "falsifier", "areas",
    "pieces", "predictions", "ai_helped", "link", "consent", "verdict", "bench", "reviewers",
    "similar", "joined_atlas",
}
REQUIRED = {"id", "title", "name_to_show", "submitted", "reviewed", "statement", "falsifier",
            "areas", "consent", "verdict", "bench", "reviewers"}
REVIEWER_KEYS = {"model", "verdict", "reasons", "measurements"}
BENCH_KEYS = {"result", "fails", "undecided", "lock"}


# --------------------------------------------------------------------------- bench vocabulary


def bench_vocabulary() -> tuple[set[str], set[str]]:
    """The quantities a theory can predict, and the catalog pieces it can name."""
    ledger = core.load_ledger()
    paths: set[str] = set()
    for c in ledger:
        paths |= core.paths_of(c.get("check"))
    _, ingredients = core.load_catalog()
    for ing in ingredients:
        paths |= set((ing.get("provides") or {}).keys())
    return paths, {i["id"] for i in ingredients}


# --------------------------------------------------------------------------- loading


def _load(path: Path) -> dict:
    data = yaml.safe_load(path.read_text(encoding="utf-8"))
    if not isinstance(data, dict):
        raise ValueError(f"{path}: not a mapping")
    return data


def _time(value) -> datetime | None:
    if isinstance(value, datetime):
        return value if value.tzinfo else value.replace(tzinfo=timezone.utc)
    if isinstance(value, str):
        try:
            return datetime.fromisoformat(value.replace("Z", "+00:00"))
        except ValueError:
            return None
    return None


def load_published(directory: Path = VERDICTS_DIR) -> list[dict]:
    """Every published record, newest reviewed first."""
    records = []
    for path in sorted(directory.glob("*.yaml")) if directory.is_dir() else []:
        data = _load(path)
        data["_file"] = path.name
        records.append(data)
    records.sort(key=lambda r: (_time(r.get("reviewed")) or datetime.min.replace(tzinfo=timezone.utc), r.get("id", "")),
                 reverse=True)
    return records


# --------------------------------------------------------------------------- combining


def combine(record: dict) -> str:
    """The verdict shown on the list. The bench outranks votes; votes never outrank a source."""
    bench = record.get("bench") or {}
    if bench.get("result") == "FAILS" and bench.get("fails"):
        return "ruled-out"
    votes = {r.get("verdict") for r in record.get("reviewers") or []}
    if len(votes) == 1:
        # A unanimous "ruled-out" still needs a cited measurement; validate_record refuses it otherwise.
        return next(iter(votes))
    return "reviewers-disagree"


def _cited_measurements(record: dict) -> list[dict]:
    out = []
    for r in record.get("reviewers") or []:
        for m in r.get("measurements") or []:
            if isinstance(m, dict) and SOURCE_RE.match(str(m.get("source", ""))):
                out.append(m)
    return out


# --------------------------------------------------------------------------- validation


def validate_record(record: dict, vocab: tuple[set[str], set[str]] | None = None) -> list[str]:
    """Problems with one published record; an empty list means it may be published."""
    rid = record.get("id", record.get("_file", "?"))
    p: list[str] = []
    keys = set(record) - {"_file"}
    extra = keys - TOP_KEYS
    if extra:
        p.append(f"{rid}: unknown fields {sorted(extra)} (an email or any other private field never goes here)")
    missing = REQUIRED - keys
    if missing:
        p.append(f"{rid}: missing {sorted(missing)}")
        return p
    if not ID_RE.match(str(record["id"])):
        p.append(f"{rid}: id must look like tc.YYYY-MM-DD.short-name")
    if record.get("_file") and record["_file"] != f"{record['id']}.yaml":
        p.append(f"{rid}: file must be named {record['id']}.yaml")
    for key, limit in (("title", TITLE_MAX), ("name_to_show", NAME_MAX), ("statement", STATEMENT_MAX)):
        text = record.get(key)
        if not isinstance(text, str) or not text.strip():
            p.append(f"{rid}: {key} must be non-empty text")
        elif len(text) > limit:
            p.append(f"{rid}: {key} is longer than {limit} characters")
    if not isinstance(record.get("falsifier"), str) or not record["falsifier"].strip():
        p.append(f"{rid}: falsifier (what observation would show it wrong) is required")
    sub, rev = _time(record.get("submitted")), _time(record.get("reviewed"))
    if not sub or not rev:
        p.append(f"{rid}: submitted and reviewed must be ISO times")
    elif rev < sub:
        p.append(f"{rid}: reviewed before it was submitted")
    areas = record.get("areas")
    if not isinstance(areas, list) or not areas or any(a not in AREAS for a in areas):
        p.append(f"{rid}: areas must be a non-empty list from {list(AREAS)}")
    link = record.get("link")
    if link is not None and not str(link).startswith("https://"):
        p.append(f"{rid}: link must start with https://")
    consent = record.get("consent") or {}
    if consent != {"publish_cc_by": True, "automated_check_understood": True}:
        p.append(f"{rid}: consent must record both boxes as true (publish under CC BY 4.0; automated check, not peer review)")

    paths, pieces = vocab or bench_vocabulary()
    for piece in record.get("pieces") or []:
        if piece not in pieces:
            p.append(f"{rid}: unknown catalog piece {piece}")
    preds = record.get("predictions") or {}
    if not isinstance(preds, dict):
        p.append(f"{rid}: predictions must map a quantity to a value")
    else:
        for path in preds:
            if path not in paths:
                p.append(f"{rid}: unknown quantity {path}")

    bench = record.get("bench")
    if not isinstance(bench, dict) or set(bench) - BENCH_KEYS or bench.get("result") not in BENCH_RESULTS:
        p.append(f"{rid}: bench must have result one of {list(BENCH_RESULTS)}")
        bench = {}
    if bench.get("result") == "FAILS" and not bench.get("fails"):
        p.append(f"{rid}: a bench FAILS must name the limits it breaks")

    reviewers = record.get("reviewers")
    if not isinstance(reviewers, list) or not reviewers:
        p.append(f"{rid}: at least one reviewer verdict is required")
        reviewers = []
    for i, r in enumerate(reviewers):
        if not isinstance(r, dict) or set(r) - REVIEWER_KEYS:
            p.append(f"{rid}: reviewer {i + 1} has unknown fields")
            continue
        if not r.get("model") or r.get("verdict") not in VERDICTS:
            p.append(f"{rid}: reviewer {i + 1} needs a model and a verdict from {list(VERDICTS)}")
        if not isinstance(r.get("reasons"), str) or not r["reasons"].strip():
            p.append(f"{rid}: reviewer {i + 1} must give reasons")
        for m in r.get("measurements") or []:
            if not isinstance(m, dict) or not m.get("what") or not SOURCE_RE.match(str(m.get("source", ""))):
                p.append(f"{rid}: reviewer {i + 1} measurement needs what and a source (doi:, arxiv: or https://)")

    verdict = record.get("verdict")
    if verdict not in COMBINED:
        p.append(f"{rid}: verdict must be one of {list(COMBINED)}")
    elif verdict == "ruled-out" and not (bench.get("result") == "FAILS" or _cited_measurements(record)):
        p.append(f"{rid}: ruled-out must point to a broken bench limit or a cited measurement, never to votes alone")
    elif not p and verdict != combine(record):
        p.append(f"{rid}: verdict {verdict} does not match the reviewers and bench (expected {combine(record)})")
    joined = record.get("joined_atlas")
    if joined is not None and not str(joined).startswith("a."):
        p.append(f"{rid}: joined_atlas must be an atlas attempt id")
    return p


def check_all(directory: Path = VERDICTS_DIR) -> list[str]:
    vocab = bench_vocabulary()
    problems: list[str] = []
    seen: set[str] = set()
    for record in load_published(directory):
        problems += validate_record(record, vocab)
        if record.get("id") in seen:
            problems.append(f"{record.get('id')}: duplicate id")
        seen.add(record.get("id"))
    return problems


# --------------------------------------------------------------------------- drafting


WORD = re.compile(r"[a-z][a-z0-9]{2,}")
STOP = set("the and for with that this from are was were its into not but can our their which what when "
           "theory model universe would will than then there these those have has had also more most".split())


def _words(text: str) -> set[str]:
    return {w for w in WORD.findall((text or "").lower()) if w not in STOP}


def similar_attempts(text: str, limit: int = 3, floor: float = 0.12) -> list[str]:
    """Atlas attempts whose wording overlaps most. A pointer for reviewers, not a judgement."""
    mine = _words(text)
    if not mine:
        return []
    scored = []
    for path in sorted(ATTEMPTS_DIR.rglob("*.yaml")):
        try:
            data = _load(path)
        except Exception:
            continue
        if not str(data.get("id", "")).startswith("a."):
            continue
        theirs = _words(f"{data.get('title', '')} {data.get('statement', '')}")
        if not theirs:
            continue
        score = len(mine & theirs) / len(mine | theirs)
        if score >= floor:
            scored.append((score, data["id"]))
    scored.sort(reverse=True)
    return [rid for _, rid in scored[:limit]]


def run_bench(submission: dict) -> dict:
    ledger = core.load_ledger()
    _, ingredients = core.load_catalog()
    by_id = {i["id"]: i for i in ingredients}
    pieces = submission.get("pieces") or []
    preds = submission.get("predictions") or {}
    if not pieces and not preds:
        return {"result": "NOT-RUN", "fails": [], "undecided": 0, "lock": core.lock_hash()}
    scope = [a for a in submission.get("areas") or [] if a in core.SECTORS] or list(core.SECTORS)
    built = core.build_candidate({"id": "submission", "ingredients": pieces, "properties": preds}, by_id)
    if built.conflicts:
        return {"result": "INCOHERENT", "fails": [], "undecided": 0, "lock": core.lock_hash()}
    result = core.screen(built.props, ledger, set(scope))
    return {"result": result.verdict, "fails": result.hard_fails, "undecided": len(result.undecided),
            "lock": core.lock_hash()}


def draft(submission: dict, record_id: str, now: datetime | None = None) -> dict:
    """A record ready for reviewers: bench result and similar entries filled, verdicts empty."""
    now = now or datetime.now(timezone.utc)
    keep = ("title", "name_to_show", "submitted", "statement", "falsifier", "areas", "pieces",
            "predictions", "ai_helped", "link", "consent")
    record = {"id": record_id}
    record.update({k: submission[k] for k in keep if submission.get(k) not in (None, "", [], {})})
    record["reviewed"] = now.replace(microsecond=0).isoformat().replace("+00:00", "Z")
    record["bench"] = run_bench(submission)
    record["reviewers"] = []
    record["similar"] = similar_attempts(f"{submission.get('title', '')} {submission.get('statement', '')}")
    record["verdict"] = None
    return record


# --------------------------------------------------------------------------- the private intake

# Theories arrive at the intake service (services/theory-intake on Railway) and stay there until
# reviewed. `pull` reads new ones with the admin token and writes submission files to a private
# folder outside the repository. The email, if any, stays in the intake.

SUBMISSION_KEYS = ("title", "name_to_show", "statement", "falsifier", "areas", "pieces",
                   "predictions", "ai_helped", "link", "consent")


def from_intake(item: dict) -> tuple[dict, bool]:
    """One theory from the intake as a submission. Returns (submission, has_email). The email is never copied."""
    got = item.get("submission") or {}
    sub = {"title": "", "name_to_show": "", "submitted": str(item.get("received_at") or "")}
    for key in SUBMISSION_KEYS:
        sub[key] = got.get(key)
    sub["areas"] = list(sub.get("areas") or [])
    sub["pieces"] = list(sub.get("pieces") or [])
    sub["predictions"] = dict(sub.get("predictions") or {})
    sub["consent"] = {"publish_cc_by": bool((got.get("consent") or {}).get("publish_cc_by")),
                      "automated_check_understood": bool((got.get("consent") or {}).get("automated_check_understood"))}
    sub["_receipt"] = item.get("receipt")
    return sub, bool(item.get("email"))


def _intake_call(method: str, path: str, body: dict | None = None) -> dict:
    """Call the atlas's own intake service. Needs INTAKE_URL and INTAKE_ADMIN_TOKEN in the environment."""
    import json
    import os
    import urllib.request

    base = os.environ.get("INTAKE_URL", "").rstrip("/")
    token = os.environ.get("INTAKE_ADMIN_TOKEN", "")
    if not base.startswith("https://") or not token:
        raise SystemExit("set INTAKE_URL (https://...) and INTAKE_ADMIN_TOKEN to reach the intake")
    data = None if body is None else json.dumps(body).encode()
    req = urllib.request.Request(base + path, data=data, method=method,
                                 headers={"Authorization": f"Bearer {token}", "Content-Type": "application/json"})
    with urllib.request.urlopen(req, timeout=30) as resp:
        return json.loads(resp.read().decode("utf-8"))


# --------------------------------------------------------------------------- command line


def _dump(data: dict) -> str:
    clean = {k: v for k, v in data.items() if not k.startswith("_")}
    return yaml.safe_dump(clean, sort_keys=False, allow_unicode=True, width=100)


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    sub = parser.add_subparsers(dest="cmd", required=True)
    sub.add_parser("check", help="validate every published record")
    d = sub.add_parser("draft", help="bench screen a submission and list similar atlas entries")
    d.add_argument("file", type=Path)
    d.add_argument("--id", required=True, help="record id, e.g. tc.2026-12-17.light-speed-drift")
    f = sub.add_parser("finalize", help="set the combined verdict and validate")
    f.add_argument("file", type=Path)
    c = sub.add_parser("pull", help="write new theories from the intake to a private folder, emails left out")
    c.add_argument("--out", type=Path, required=True, help="a private folder outside the repository")
    c.add_argument("--limit", type=int, default=10, help="how many, oldest first (default 10)")
    m = sub.add_parser("mark", help="set a theory's status in the intake")
    m.add_argument("receipt")
    m.add_argument("status", choices=("new", "reviewing", "published", "declined"))
    args = parser.parse_args(argv)

    if args.cmd == "pull":
        out = args.out.resolve()
        if out == ROOT or ROOT in out.parents:
            print("--out must be outside the repository: submissions are private until reviewed", file=sys.stderr)
            return 1
        out.mkdir(parents=True, exist_ok=True)
        for item in _intake_call("GET", f"/admin/theories?status=new&limit={max(1, min(200, args.limit))}")["theories"]:
            sub, has_email = from_intake(item)
            name = f"submission-{sub['_receipt']}.yaml"
            (out / name).write_text(_dump(sub), encoding="utf-8")
            print(f"{name}  {sub['submitted']}  {sub['title'][:60]}{'  (email in the intake)' if has_email else ''}")
        return 0
    if args.cmd == "mark":
        print(_intake_call("POST", f"/admin/theories/{args.receipt}", {"status": args.status}))
        return 0

    if args.cmd == "check":
        problems = check_all()
        for line in problems:
            print(line, file=sys.stderr)
        n = len(load_published())
        if problems:
            print(f"{len(problems)} problem(s) in theory-checks/", file=sys.stderr)
            return 1
        print(f"theory checks valid: {n} published")
        return 0
    if args.cmd == "draft":
        sys.stdout.write(_dump(draft(_load(args.file), args.id)))
        return 0
    record = _load(args.file)
    record["verdict"] = combine(record)
    record["_file"] = args.file.name
    problems = validate_record(record)
    if problems:
        for line in problems:
            print(line, file=sys.stderr)
        return 1
    args.file.write_text(_dump(record), encoding="utf-8")
    print(f"{record['id']}: {record['verdict']}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
