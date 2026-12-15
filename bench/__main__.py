"""Command line for the candidate test bench.

    python3 -m bench check                 # validate files and calibration (exit 1 on problems)
    python3 -m bench calibrate             # screen calibration candidates, print a table
    python3 -m bench screen FILE.yaml      # screen your own candidate file
    python3 -m bench generate --out DIR    # combine all ingredients, screen every combination
    python3 -m bench sample N              # draw N combinations with gate-assigned seeds
    python3 -m bench report                # rewrite bench/REPORT.md
    python3 -m bench lock                  # print the lock hash of ledger + catalog + candidates

Any run command takes --expect-lock HASH and refuses to run if the files changed since.
"""

from __future__ import annotations

import argparse
import sys
from pathlib import Path

import yaml

from bench import core, generate, validate


def _calibration_rows(ledger, by_id, candidates):
    rows = []
    for cand in candidates:
        built = core.build_candidate(cand, by_id)
        result = core.screen(built.props, ledger, set(cand["scope"]))
        expect = cand.get("expect") or {}
        if expect.get("fails"):
            wanted = set(expect["fails"])
            ok = wanted <= set(result.hard_fails)
            expected = "fail: " + ", ".join(sorted(wanted))
        else:
            ok = not result.hard_fails
            expected = "no hard fails"
        rows.append({"id": cand["id"], "from": cand.get("from_attempt", ""), "verdict": result.verdict,
                     "fails": result.hard_fails, "undecided": len(result.undecided), "expected": expected,
                     "ok": ok, "targets": result.targets_met})
    return rows


def _print_rows(rows):
    for r in rows:
        mark = "ok " if r["ok"] else "BAD"
        print(f"{mark} {r['id']:<34} {r['verdict']:<16} fails={','.join(r['fails']) or '-'}  undecided={r['undecided']}  expected {r['expected']}")


def cmd_check(_args) -> int:
    problems, warnings = validate.check()
    for w in warnings:
        print(f"warning: {w}")
    for p in problems:
        print(p, file=sys.stderr)
    if problems:
        print(f"{len(problems)} problem(s) in bench/", file=sys.stderr)
        return 1
    ledger = core.load_ledger()
    _, ingredients = core.load_catalog()
    print(f"bench valid: {sum(c['tier'] == 'hard' for c in ledger)} hard constraints, "
          f"{sum(c['tier'] == 'target' for c in ledger)} targets, {len(ingredients)} ingredients, "
          f"{len(core.load_candidates())} candidates ({len(warnings)} warnings)")
    return 0


def cmd_calibrate(_args) -> int:
    ledger = core.load_ledger()
    _, ingredients = core.load_catalog()
    by_id = {i["id"]: i for i in ingredients}
    rows = _calibration_rows(ledger, by_id, [c for c in core.load_candidates() if c["role"] == "calibration"])
    _print_rows(rows)
    bad = sum(not r["ok"] for r in rows)
    print(f"{len(rows) - bad}/{len(rows)} calibration candidates behave as the atlas records")
    return 1 if bad else 0


def cmd_screen(args) -> int:
    ledger = core.load_ledger()
    _, ingredients = core.load_catalog()
    by_id = {i["id"]: i for i in ingredients}
    data = yaml.safe_load(Path(args.file).read_text(encoding="utf-8"))
    for cand in data.get("candidates") or []:
        built = core.build_candidate(cand, by_id)
        if built.conflicts:
            print(f"{cand['id']}: INCOHERENT {built.conflicts}")
            continue
        result = core.screen(built.props, ledger, set(cand.get("scope") or core.SECTORS))
        print(f"{cand['id']}: {result.verdict}")
        for cid, res in result.results.items():
            if cid.startswith("t."):
                print(f"   {'MET' if res == core.PASS else 'NOT-MET' if res == core.FAIL else res:<14} {cid} (target)")
            elif res in (core.FAIL, core.UNDECIDED):
                print(f"   {res:<14} {cid}")
    return 0


def cmd_generate(args) -> int:
    ledger = core.load_ledger()
    slots, ingredients = core.load_catalog()
    run = generate.exhaustive(ledger, slots, ingredients)
    run["lock"] = core.lock_hash()
    if args.out:
        out = Path(args.out)
        out.mkdir(parents=True, exist_ok=True)
        (out / "generate.json").write_text(core.dumps(run), encoding="utf-8")
    print(f"space {run['space']:,}  incoherent {run['incoherent']:,}  failed {run['failed']:,}  survived {run['survived']:,}")
    return 0


def cmd_sample(args) -> int:
    ledger = core.load_ledger()
    slots, ingredients = core.load_catalog()
    lock = core.lock_hash()
    rows = generate.sample(ledger, slots, ingredients, lock, args.n)
    for r in rows:
        print(f"{r['verdict']:<16} {' + '.join(r['ingredients'])}  {','.join(r.get('hard_fails') or [])}")
    return 0


def cmd_lock(_args) -> int:
    print(core.lock_hash())
    return 0


def cmd_report(args) -> int:
    from bench.report import write_report
    path = write_report()
    print(f"wrote {path.relative_to(core.ROOT)}")
    return 0


def main(argv=None) -> int:
    parser = argparse.ArgumentParser(prog="python3 -m bench", description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--expect-lock", help="refuse to run unless the lock hash matches")
    sub = parser.add_subparsers(dest="cmd", required=True)
    sub.add_parser("check").set_defaults(fn=cmd_check)
    sub.add_parser("calibrate").set_defaults(fn=cmd_calibrate)
    p = sub.add_parser("screen")
    p.add_argument("file")
    p.set_defaults(fn=cmd_screen)
    p = sub.add_parser("generate")
    p.add_argument("--out")
    p.set_defaults(fn=cmd_generate)
    p = sub.add_parser("sample")
    p.add_argument("n", type=int)
    p.set_defaults(fn=cmd_sample)
    sub.add_parser("report").set_defaults(fn=cmd_report)
    sub.add_parser("lock").set_defaults(fn=cmd_lock)
    args = parser.parse_args(argv)
    if args.expect_lock and args.expect_lock != core.lock_hash():
        print(f"lock mismatch: files hash to {core.lock_hash()}, expected {args.expect_lock}", file=sys.stderr)
        return 2
    return args.fn(args)


if __name__ == "__main__":
    sys.exit(main())
