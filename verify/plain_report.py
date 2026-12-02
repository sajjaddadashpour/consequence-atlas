"""Count and list records that still need a plain-English block.

    python3 -m verify.plain_report              counts per kind and field/author
    python3 -m verify.plain_report --missing    also list every id that has none
    python3 -m verify.plain_report --json
"""

from __future__ import annotations

import argparse
import json
import sys
from collections import Counter, defaultdict
from pathlib import Path

from .plain import PLAIN_KINDS
from .validate import repo_root, validate_root


def _owner(doc) -> str:
    data = doc.document
    if doc.kind == "crosslink":
        return str(data.get("proposed_by") or "unknown")
    if doc.kind == "card":
        author = data.get("author")
        return str(author if isinstance(author, str) else (author or {}).get("name", "unknown"))
    return "unknown"


def _group(doc) -> str:
    data = doc.document
    if doc.kind == "crosslink":
        a = (data.get("a") or {}).get("field", "?")
        b = (data.get("b") or {}).get("field", "?")
        return "/".join(sorted({a, b}))
    if doc.kind == "card":
        return "dead-end" if doc.path.startswith("dead-ends/") else "card"
    return "atlas-link"


def collect(root: Path) -> dict:
    report = validate_root(root)
    rows = []
    for doc in report.documents:
        if doc.kind not in PLAIN_KINDS or doc.path.startswith("examples/"):
            continue
        rows.append(doc)
    out: dict = {"kinds": {}, "missing": defaultdict(list), "by_owner": defaultdict(Counter), "by_group": defaultdict(Counter)}
    for doc in rows:
        k = out["kinds"].setdefault(doc.kind, {"total": 0, "with_plain": 0})
        k["total"] += 1
        has = isinstance(doc.document.get("plain"), dict)
        k["with_plain"] += int(has)
        if not has:
            out["missing"][doc.kind].append(doc.document.get("id"))
            out["by_owner"][doc.kind][_owner(doc)] += 1
            out["by_group"][doc.kind][_group(doc)] += 1
    return out


def pairs(root: Path, as_json: bool) -> int:
    report = validate_root(root)
    table: dict[str, dict] = {}
    for doc in report.documents:
        if doc.kind != "crosslink" or doc.path.startswith("examples/"):
            continue
        d = doc.document
        a, b = (d.get("a") or {}).get("field", "?"), (d.get("b") or {}).get("field", "?")
        key = " + ".join(sorted({a, b})) if a != b else f"{a} (within)"
        row = table.setdefault(key, {"total": 0, "claim": Counter(), "support": Counter(), "label": Counter(), "link_type": Counter()})
        row["total"] += 1
        row["claim"][d.get("claim")] += 1
        row["support"][d.get("support")] += 1
        row["label"][d.get("label")] += 1
        row["link_type"][d.get("link_type") or "(untagged)"] += 1
    ordered = sorted(table.items(), key=lambda kv: -kv[1]["total"])
    if as_json:
        json.dump({k: {**{x: (dict(y) if isinstance(y, Counter) else y) for x, y in v.items()}} for k, v in ordered}, sys.stdout, indent=2)
        print()
        return 0
    print(f"{sum(v['total'] for v in table.values())} cross-field links in {len(table)} field pairs")
    for key, v in ordered:
        tags = ", ".join(f"{c} {n}" for c, n in v["claim"].most_common())
        sup = ", ".join(f"{c} {n}" for c, n in v["support"].most_common())
        print(f"{v['total']:4d}  {key:34s} claim: {tags} | support: {sup}")
    return 0


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(prog="verify.plain_report")
    parser.add_argument("--root", type=Path, default=None)
    parser.add_argument("--missing", action="store_true", help="list ids without a plain block")
    parser.add_argument("--json", action="store_true")
    parser.add_argument("--pairs", action="store_true", help="count cross-field links per field pair, with claim, support and link_type tags")
    args = parser.parse_args(argv)
    if args.pairs:
        return pairs((args.root or repo_root()).resolve(), args.json)
    data = collect((args.root or repo_root()).resolve())
    if args.json:
        json.dump(
            {
                "kinds": data["kinds"],
                "missing": data["missing"] if args.missing else {k: len(v) for k, v in data["missing"].items()},
                "by_owner": {k: dict(v) for k, v in data["by_owner"].items()},
                "by_group": {k: dict(v) for k, v in data["by_group"].items()},
            },
            sys.stdout, indent=2,
        )
        print()
        return 0
    total = sum(v["total"] for v in data["kinds"].values())
    have = sum(v["with_plain"] for v in data["kinds"].values())
    print(f"plain blocks: {have} of {total} records ({total - have} still need one)")
    for kind, v in data["kinds"].items():
        print(f"  {kind}: {v['with_plain']} of {v['total']}")
        print("    by writer/owner:", ", ".join(f"{a} {n}" for a, n in data["by_owner"][kind].most_common()))
        print("    by group:", ", ".join(f"{a} {n}" for a, n in data["by_group"][kind].most_common()))
        if args.missing:
            for ident in sorted(data["missing"][kind]):
                print("      -", ident)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
