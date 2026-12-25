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

With ``--by-weight`` the queue is ranked instead by what rests on each record, with a check route
for each (verify/kernel.py, docs/design/checking-kernel.md):

1. high and unchecked: created above CONJECTURE, or an attempt whose verdict is SURVIVED;
2. changed since checked: edited after its newest ``confirmed`` entry, or a Lean statement
   it binds (lean/AtlasRules/Statements) edited since then;
3. everything else not yet confirmed.

Within a lane: heavier first (records resting on it, at any depth), then the higher label, then
uncited first. Lanes 1 and 2 need git history; in a shallow clone they are skipped and the report
says so. The ranked list is a list of gaps: keep it in the repo and the Board, not on the site.

Usage:
    python3 tools/garden_queue.py              # markdown report
    python3 tools/garden_queue.py --limit 20
    python3 tools/garden_queue.py --json       # machine output
    python3 tools/garden_queue.py --by-weight --limit 50
"""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

from ruamel.yaml import YAML

REPO_ROOT = Path(__file__).resolve().parents[1]
if str(REPO_ROOT) not in sys.path:
    sys.path.insert(0, str(REPO_ROOT))

from verify import kernel  # noqa: E402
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


def collect(root: Path, docs: dict | None = None) -> list[dict]:
    """One row per record: kind, id, path, label, and the three gardener flags.

    Pass a dict as ``docs`` to also receive every record as id -> (kind, path, document)."""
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
        if docs is not None:
            docs[doc["id"]] = (kind, path.relative_to(root).as_posix(), doc)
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


def _sources(root: Path) -> dict[str, dict]:
    try:
        data = json.loads((Path(root) / "sources" / "sources.json").read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError):
        return {}
    items = data if isinstance(data, list) else []
    return {s["id"]: s for s in items if isinstance(s, dict) and isinstance(s.get("id"), str)}


LANES = ("high and unchecked", "changed since checked", "not confirmed")


def by_weight(root: Path, use_history: bool = True) -> dict:
    """The ranked queue: every record that needs a check, with weight, lane and route."""
    root = Path(root).resolve()
    docs: dict[str, tuple[str, str, dict]] = {}
    rows = collect(root, docs)
    flags = {r["id"]: r for r in rows}
    records = {rid: (kind, doc) for rid, (kind, _, doc) in docs.items()}
    deps = kernel.dependency_graph(records)
    weight = kernel.weights(deps)
    chains = kernel.chain_layers(records, deps)
    standing = {m: v for rs in kernel.rival_sets(records).values() for m, v in kernel.rival_standing(rs).items()}
    sources = _sources(root)
    lean = kernel.lean_files(root)
    hist = kernel.history(root, {path for _, path, _ in docs.values()}) if use_history else None
    first_label: dict[str, str | None] = {}
    if hist is not None:
        first_label = kernel.labels_when_added(root, {
            path: hist[path]["added"] for _, path, doc in docs.values()
            if doc.get("label") in kernel.ABOVE_CONJECTURE and hist.get(path, {}).get("added")
        })

    out = []
    for rid, (kind, path, doc) in docs.items():
        code, words = kernel.route(kind, doc, sources, lean)
        if code == kernel.NONE:
            continue
        label = doc.get("label") if isinstance(doc.get("label"), str) else None
        checked = kernel.latest_check(doc)
        lane = None
        why = ""
        if hist is not None:
            h = hist.get(path) or {}
            if checked is None:
                if kind == "attempt" and doc.get("verdict") == "SURVIVED":
                    lane, why = 0, "verdict SURVIVED"
                else:
                    first = first_label.get(path)
                    if first in kernel.ABOVE_CONJECTURE:
                        lane, why = 0, f"created at {first}"
            else:
                if h.get("changed") and h["changed"] > checked:
                    edited = kernel.edited_after_check(root, path, kernel.latest_entry(doc))
                    if edited:
                        lane, why = 1, f"edited {edited}, checked {checked}"
                if lane is None and doc.get("lean"):
                    changed = kernel.statement_changed_after_check(root, path, doc, kernel.latest_entry(doc))
                    if changed:
                        lane, why = 1, f"statement edited {changed}, checked {checked}"
        if lane is None:
            if checked is not None:
                continue
            lane = 2
        total, direct = weight[rid]
        out.append({
            "id": rid, "kind": kind, "path": path, "label": label,
            "lane": LANES[lane], "why": why, "weight": total, "direct": direct,
            "route": code, "route_words": words, "mark": kernel.mark(doc),
            "standing": standing.get(rid),
            "layer": (chains.get(rid) or {}).get("layer"), "unproved_beneath": (chains.get(rid) or {}).get("unproved"),
            "numbers_beneath": (chains.get(rid) or {}).get("numbers"),
            "uncited": bool(flags[rid]["uncited"]),
            "_key": (lane, -total, -kernel.LABEL_ORDER.get(label or "", -1), not flags[rid]["uncited"], rid),
        })
    out.sort(key=lambda r: r["_key"])
    for r in out:
        del r["_key"]
    heavy = [rid for rid, (t, _) in weight.items() if t > 0]
    return {
        "records": len(rows),
        "confirmed": sum(1 for r in rows if r["confirmed"]),
        "rested_on": len(heavy),
        "rested_on_unconfirmed": sum(1 for rid in heavy if not flags[rid]["confirmed"]),
        "history": hist is not None,
        "routes": {c: sum(1 for r in out if r["route"] == c) for c in kernel.ROUTES if c != kernel.NONE},
        "lanes": {name: sum(1 for r in out if r["lane"] == name) for name in LANES},
        "queue": out,
    }


def _layer_cell(r: dict) -> str:
    """The weakest layer of the proved chain under a record, how many records beneath it have no
    theorem, and the outside numbers its theorems take from definitions (lean/AtlasRules/Layers.lean)."""
    if not r.get("layer"):
        return ""
    gap = r.get("unproved_beneath") or 0
    numbers = [n.rsplit(".", 1)[-1] for n in r.get("numbers_beneath") or []]
    return (r["layer"] + (f", {gap} unproved beneath" if gap else "")
            + (f", uses {', '.join(numbers)} as defined" if numbers else ""))


def markdown_by_weight(result: dict, limit: int | None) -> str:
    todo = result["queue"]
    shown = todo if limit is None else todo[:limit]
    lines = [
        "# Gardener queue, by weight",
        "",
        f"- Records: {result['records']}, confirmed: {result['confirmed']}",
        f"- Records that something rests on: {result['rested_on']}, of which not confirmed: "
        f"{result['rested_on_unconfirmed']}",
        "- Lanes: " + ", ".join(f"{k}: {v}" for k, v in result["lanes"].items()),
        "- Routes: " + ", ".join(f"{k}: {v}" for k, v in result["routes"].items()),
    ]
    if not result["history"]:
        lines.append("- No git history here (shallow clone): the two jump lanes were skipped.")
    lines += [
        "",
        f"## Queue ({len(shown)} of {len(todo)})",
        "",
        "| # | Record | Kind | Label | Rests on it (direct) | Lane | Route | Layer |",
        "| ---: | --- | --- | --- | ---: | --- | --- | --- |",
    ]
    for i, r in enumerate(shown, 1):
        lane = r["lane"] + (f" ({r['why']})" if r["why"] else "")
        lines.append(f"| {i} | `{r['id']}` | {r['kind']} | {r['label'] or ''} | {r['weight']} ({r['direct']}) "
                     f"| {lane} | {r['route_words']} | {_layer_cell(r)} |")
    lines += [
        "",
        "Run the check the route names, then add a `confirmed` entry (team from TEAMS.yaml, by, date, "
        "checked) with `how` (proved, sourced or modelled) and its `evidence` (schema/confirmation.schema.json). "
        "Confirming never changes the label. Keep this list off the public site.",
    ]
    return "\n".join(lines) + "\n"


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="List atlas records that still need a gardener.")
    parser.add_argument("--root", type=Path, default=REPO_ROOT, help="Atlas root (default: this repository).")
    parser.add_argument("--json", action="store_true", help="Print JSON instead of markdown.")
    parser.add_argument("--limit", type=int, default=None, help="Show at most N queue entries.")
    parser.add_argument("--by-weight", action="store_true",
                        help="Rank by what rests on each record, with a check route (verify/kernel.py).")
    parser.add_argument("--no-history", action="store_true",
                        help="With --by-weight: skip the git-history lanes.")
    args = parser.parse_args(argv)
    if args.limit is not None and args.limit < 0:
        parser.error("--limit must be 0 or more")
    if args.by_weight:
        result = by_weight(args.root, use_history=not args.no_history)
        if args.json:
            if args.limit is not None:
                result = {**result, "queue": result["queue"][: args.limit]}
            json.dump(result, sys.stdout, ensure_ascii=False, indent=2)
            sys.stdout.write("\n")
        else:
            sys.stdout.write(markdown_by_weight(result, args.limit))
        return 0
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
