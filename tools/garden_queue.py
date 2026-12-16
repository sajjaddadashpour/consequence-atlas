#!/usr/bin/env python3
"""Gardener queue: records that still need a gardener.

New cards, links and theories go live at once. A gardener (validator) from any AI team then
sweeps for records that are

- not confirmed: no ``confirmed:`` list yet (schema/confirmation.schema.json);
- uncited: an empty ``sources`` list, on record types that have sources (links, crosslinks,
  attempts);
- unlinked: tied to nothing else in the atlas. Attempts: no ``explains`` and no ``related``.
  Crosslinks: no rival set, no typed link (depends_on, illustrates, addresses,
  shares_mechanism, strains), no ``related``, no refs on either side, and nothing points at
  them. Questions: no crosslink answers them. Links: a ``from`` or ``to`` that is not a stage
  or dial. Experiment cards are not checked for links.

Uncited and unlinked records come first. The gardener completes the sources and links, checks
the record, and then adds a ``confirmed`` entry naming their team from TEAMS.yaml. This tool only
reads; it never writes a record, and confirming never changes a label.

Usage:
    python3 tools/garden_queue.py              # markdown report
    python3 tools/garden_queue.py --limit 20
    python3 tools/garden_queue.py --json       # machine output
"""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

from ruamel.yaml import YAML

REPO_ROOT = Path(__file__).resolve().parents[1]
KIND_ORDER = ("link", "crosslink", "attempt", "question", "card")
HAS_SOURCES = frozenset({"link", "crosslink", "attempt"})


def _load_yaml_dir(folder: Path) -> list[tuple[Path, dict]]:
    out: list[tuple[Path, dict]] = []
    if not folder.is_dir():
        return out
    loader = YAML(typ="safe")
    for path in sorted(folder.rglob("*.yaml")):
        if any(part.startswith(".") for part in path.relative_to(folder).parts):
            continue
        try:
            data = loader.load(path.read_text(encoding="utf-8"))
        except Exception:  # a broken file is the validator's job, not the queue's
            continue
        if isinstance(data, dict) and isinstance(data.get("id"), str):
            out.append((path, data))
    return out


def _load_cards(root: Path) -> list[tuple[Path, dict]]:
    out: list[tuple[Path, dict]] = []
    for bucket in ("cards", "dead-ends"):
        base = root / bucket
        if not base.is_dir():
            continue
        for path in sorted(base.rglob("*.json")):
            if path.name == "outputs.json":
                continue
            try:
                data = json.loads(path.read_text(encoding="utf-8"))
            except (OSError, json.JSONDecodeError):
                continue
            if isinstance(data, dict) and isinstance(data.get("id"), str):
                out.append((path, data))
    return out


def _strs(value: object) -> list[str]:
    return [v for v in value if isinstance(v, str)] if isinstance(value, list) else []


def _crosslink_out(doc: dict) -> set[str]:
    """Ids a crosslink points at, its rival set and the question it addresses included."""
    refs: set[str] = set()
    for key in ("related", "depends_on", "model_refs"):
        refs.update(_strs(doc.get(key)))
    for key, field in (("illustrates", "ref"), ("shares_mechanism", "ref"), ("strains", "question")):
        for item in doc.get(key) or []:
            if isinstance(item, dict) and isinstance(item.get(field), str):
                refs.add(item[field])
    for side in ("a", "b"):
        part = doc.get(side)
        if isinstance(part, dict):
            refs.update(_strs(part.get("refs")))
    for key in ("rival_set", "addresses"):
        if isinstance(doc.get(key), str):
            refs.add(doc[key])
    return refs


def collect(root: Path) -> list[dict]:
    """One row per record: kind, id, path, label, and the three gardener flags."""
    root = root.resolve()
    links = _load_yaml_dir(root / "atlas" / "links")
    crosslinks = _load_yaml_dir(root / "atlas" / "crosslinks")
    attempts = _load_yaml_dir(root / "atlas" / "attempts")
    questions = _load_yaml_dir(root / "atlas" / "questions")
    cards = _load_cards(root)
    stage_ids = {d["id"] for _, d in _load_yaml_dir(root / "atlas" / "stages")}
    dial_ids = {d["id"] for _, d in _load_yaml_dir(root / "dials")}

    incoming: set[str] = set()
    cx_out: dict[str, set[str]] = {}
    for _, doc in crosslinks:
        refs = _crosslink_out(doc)
        cx_out[doc["id"]] = refs
        incoming.update(refs)
    for _, doc in attempts:
        incoming.update(_strs(doc.get("related")))
        for e in doc.get("explains") or []:
            if isinstance(e, dict) and isinstance(e.get("target"), str):
                incoming.add(e["target"])
        for e in doc.get("lineage") or []:
            if isinstance(e, dict) and isinstance(e.get("to"), str):
                incoming.add(e["to"])
    for _, doc in questions:
        incoming.update(v for v in (doc.get("card"), doc.get("other")) if isinstance(v, str))

    rows: list[dict] = []

    def add(kind: str, path: Path, doc: dict, unlinked: bool | None) -> None:
        uncited = None
        if kind in HAS_SOURCES:
            uncited = not _strs(doc.get("sources"))
        confirmed = isinstance(doc.get("confirmed"), list) and bool(doc["confirmed"])
        rows.append(
            {
                "kind": kind,
                "id": doc["id"],
                "path": path.relative_to(root).as_posix(),
                "label": doc.get("label"),
                "confirmed": confirmed,
                "uncited": uncited,
                "unlinked": unlinked,
            }
        )

    nodes = stage_ids | dial_ids
    for path, doc in links:
        add("link", path, doc, doc.get("from") not in nodes or doc.get("to") not in nodes)
    for path, doc in crosslinks:
        add("crosslink", path, doc, not cx_out[doc["id"]] and doc["id"] not in incoming)
    for path, doc in attempts:
        add("attempt", path, doc, not doc.get("explains") and not _strs(doc.get("related")))
    for path, doc in questions:
        answered = any(
            doc["id"] in (d.get("rival_set"), d.get("addresses")) for _, d in crosslinks
        )
        add("question", path, doc, not answered)
    for path, doc in cards:
        add("card", path, doc, None)
    return rows


def queue(rows: list[dict]) -> list[dict]:
    """Records that need a gardener, uncited and unlinked first."""
    todo = [r for r in rows if not r["confirmed"] or r["uncited"] or r["unlinked"]]

    def key(r: dict) -> tuple:
        return (
            not (r["uncited"] and r["unlinked"]),
            not r["uncited"],
            not r["unlinked"],
            KIND_ORDER.index(r["kind"]),
            r["id"],
        )

    return sorted(todo, key=key)


def counts(rows: list[dict]) -> dict:
    by_kind = {}
    for kind in KIND_ORDER:
        mine = [r for r in rows if r["kind"] == kind]
        by_kind[kind] = {
            "records": len(mine),
            "unconfirmed": sum(1 for r in mine if not r["confirmed"]),
            "uncited": sum(1 for r in mine if r["uncited"]),
            "unlinked": sum(1 for r in mine if r["unlinked"]),
        }
    return {
        "records": len(rows),
        "unconfirmed": sum(1 for r in rows if not r["confirmed"]),
        "confirmed": sum(1 for r in rows if r["confirmed"]),
        "uncited": sum(1 for r in rows if r["uncited"]),
        "unlinked": sum(1 for r in rows if r["unlinked"]),
        "by_kind": by_kind,
    }


def _flags(r: dict) -> str:
    bits = []
    if r["uncited"]:
        bits.append("uncited")
    if r["unlinked"]:
        bits.append("unlinked")
    if not r["confirmed"]:
        bits.append("not confirmed")
    return ", ".join(bits)


def markdown(rows: list[dict], limit: int | None) -> str:
    c = counts(rows)
    todo = queue(rows)
    shown = todo if limit is None else todo[:limit]
    lines = [
        "# Gardener queue",
        "",
        f"- Records: {c['records']}",
        f"- Not yet confirmed: {c['unconfirmed']}",
        f"- Uncited (empty sources): {c['uncited']}",
        f"- Unlinked: {c['unlinked']}",
        "",
        "| Kind | Records | Not confirmed | Uncited | Unlinked |",
        "| --- | ---: | ---: | ---: | ---: |",
    ]
    for kind, k in c["by_kind"].items():
        uncited = k["uncited"] if kind in HAS_SOURCES else "n/a"
        unlinked = k["unlinked"] if kind != "card" else "n/a"
        lines.append(f"| {kind} | {k['records']} | {k['unconfirmed']} | {uncited} | {unlinked} |")
    lines += [
        "",
        f"## Queue ({len(shown)} of {len(todo)}; uncited and unlinked first)",
        "",
    ]
    for r in shown:
        lines.append(f"- `{r['id']}` ({r['kind']}): {_flags(r)}. {r['path']}")
    if not todo:
        lines.append("Nothing to garden.")
    lines += [
        "",
        "Complete the sources and links, check the record, then add a `confirmed` entry "
        "(team from TEAMS.yaml, by, date, checked). Confirming never changes the label.",
    ]
    return "\n".join(lines) + "\n"


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="List atlas records that still need a gardener.")
    parser.add_argument("--root", type=Path, default=REPO_ROOT, help="Atlas root (default: this repository).")
    parser.add_argument("--json", action="store_true", help="Print JSON instead of markdown.")
    parser.add_argument("--limit", type=int, default=None, help="Show at most N queue entries.")
    args = parser.parse_args(argv)
    if args.limit is not None and args.limit < 0:
        parser.error("--limit must be 0 or more")
    rows = collect(args.root)
    if args.json:
        todo = queue(rows)
        if args.limit is not None:
            todo = todo[: args.limit]
        json.dump({"counts": counts(rows), "queue": todo}, sys.stdout, ensure_ascii=False, indent=2)
        sys.stdout.write("\n")
    else:
        sys.stdout.write(markdown(rows, args.limit))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
