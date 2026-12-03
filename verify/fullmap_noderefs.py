"""Report which crosslink ends could be tied to an existing node id without new data.

This supports docs/fullmap/node-ref-proposal.md. It reads the repository and
changes nothing. It looks only at crosslinks whose own claim is causal or a
constraint (the ones a causal chain would run through), and at each of their
two ends (a and b). An end is one of:

    structured       the end already lists refs and at least one is a node id
    id-in-text       the end's text names one node id (exactly one)
    exact-name       the end's text, or its first sentence, equals one node's name
                     after lower-casing and dropping punctuation
    near-name        the same, with difflib ratio >= 0.90 and one best node
    ambiguous        more than one candidate, a name only contained in the text,
                     or a near miss (ratio 0.80 to 0.90): a person must choose
    unmatched        nothing matches

Only structured, id-in-text, exact-name and near-name ends count as resolved.
Nothing is written to a card.

    python3 -m verify.fullmap_noderefs
    python3 -m verify.fullmap_noderefs --md docs/fullmap/noderef-candidates.md
"""

from __future__ import annotations

import argparse
import difflib
import json
import re
import sys
from collections import Counter, defaultdict
from pathlib import Path

from verify.gen_fullmap import ROOT, _load_yaml_dir, build_fullmap

NEAR = 0.90
NEAR_MISS = 0.80
ID_RE = re.compile(r"\b(?:x|a|l|c)\.[a-z0-9][a-z0-9.\-]*[a-z0-9]")
SKIP_KINDS = {"field", "meaning"}


def _norm(text: object) -> str:
    return " ".join(re.sub(r"[^a-z0-9]+", " ", str(text).lower()).split())


def _first_sentence(text: str) -> str:
    """First sentence, without a leading "Rival:" (the form programs use in a crosslink end)."""
    first = re.split(r"(?<=[.!?])\s", " ".join(str(text).split()), maxsplit=1)[0]
    return re.sub(r"^Rival:\s*", "", first)


def analyse(root: Path = ROOT, fullmap: dict | None = None) -> dict:
    doc = fullmap or build_fullmap(root)
    nodes = {n["id"]: n for n in doc["nodes"]}
    names: dict[str, set[str]] = defaultdict(set)
    for nid, node in nodes.items():
        if node["kind"] in SKIP_KINDS:
            continue
        names[_norm(node["name"])].add(nid)
    name_list = sorted(names)
    crosslinks = dict((d["id"], (path, d)) for path, d in _load_yaml_dir(root, "atlas/crosslinks"))
    typed = [n for n in doc["nodes"] if n["kind"] == "crosslink" and n["claim_class"] in ("causal", "constraint")]

    ends = []
    for xl in typed:
        path, data = crosslinks[xl["id"]]
        for side in ("a", "b"):
            end = data[side]
            text = str(end.get("pattern") or "")
            rec = {"crosslink": xl["id"], "side": side, "field": end.get("field"), "class": xl["claim_class"],
                   "path": path, "text": _short(text)}
            refs = [r for r in (end.get("refs") or []) if r in nodes and r != xl["id"]]
            if refs:
                rec.update(status="structured", candidates=sorted(refs),
                           ref_kinds=sorted({nodes[r]["kind"] for r in refs}))
                ends.append(rec)
                continue
            ids = sorted((set(ID_RE.findall(text)) & set(nodes)) - {xl["id"]})
            norm_text = _norm(text)
            exact = set(names.get(norm_text, ())) | set(names.get(_norm(_first_sentence(text)), ()))
            exact.discard(xl["id"])
            if len(ids) == 1:
                rec.update(status="id-in-text", candidates=ids)
            elif len(ids) > 1:
                rec.update(status="ambiguous", why="several ids in the text", candidates=ids)
            elif len(exact) == 1:
                rec.update(status="exact-name", candidates=sorted(exact))
            elif len(exact) > 1:
                rec.update(status="ambiguous", why="several nodes share this exact name", candidates=sorted(exact))
            else:
                head = norm_text[:200]
                scored = []
                for name in name_list:
                    sm = difflib.SequenceMatcher(None, head, name[:200], autojunk=False)
                    if sm.real_quick_ratio() < NEAR_MISS or sm.quick_ratio() < NEAR_MISS:
                        continue
                    ratio = sm.ratio()
                    if ratio >= NEAR_MISS:
                        scored.append((ratio, name))
                scored.sort(key=lambda t: (-t[0], t[1]))
                best = [(r, nm) for r, nm in scored if r >= NEAR]
                contained = sorted(nid for nm, ids_ in names.items() if len(nm.split()) >= 3 and nm in norm_text
                                   for nid in ids_ if nid != xl["id"])
                if len(best) == 1 and len(names[best[0][1]] - {xl["id"]}) == 1:
                    rec.update(status="near-name", candidates=sorted(names[best[0][1]] - {xl["id"]}),
                               ratio=round(best[0][0], 3))
                elif best:
                    rec.update(status="ambiguous", why="several near-equal names",
                               candidates=sorted({nid for _, nm in best for nid in names[nm]} - {xl["id"]}))
                elif contained:
                    rec.update(status="ambiguous", why="a node name appears inside the text, not equal to it",
                               candidates=contained[:8])
                elif scored:
                    rec.update(status="ambiguous", why=f"near miss (ratio {scored[0][0]:.2f})",
                               candidates=sorted(names[scored[0][1]] - {xl["id"]}))
                else:
                    rec.update(status="unmatched", candidates=[])
            ends.append(rec)

    by_status = Counter(e["status"] for e in ends)
    per_link = defaultdict(list)
    for e in ends:
        per_link[e["crosslink"]].append(e["status"])
    resolved_states = {"structured", "id-in-text", "exact-name", "near-name"}
    both = sum(1 for v in per_link.values() if all(st in resolved_states for st in v))
    already_both = sum(1 for v in per_link.values() if all(st == "structured" for st in v))
    unresolved_before = [e for e in ends if e["status"] != "structured"]
    gain = sum(1 for e in ends if e["status"] in ("id-in-text", "exact-name", "near-name"))
    return {
        "source_commit": doc.get("source_commit"),
        "crosslinks_checked": len(typed),
        "by_class": dict(Counter(n["claim_class"] for n in typed)),
        "ends_checked": len(ends),
        "ends_by_status": dict(sorted(by_status.items())),
        "ends_already_structured": by_status.get("structured", 0),
        "ends_not_structured": len(unresolved_before),
        "ends_newly_resolvable_by_exact_or_near_match": gain,
        "crosslinks_with_both_ends_structured": already_both,
        "crosslinks_with_both_ends_resolved_after_auto": both,
        "structured_ref_kinds": dict(sorted(Counter(k for e in ends if e["status"] == "structured" for k in e["ref_kinds"]).items())),
        "ends": ends,
    }


def _short(text: str, limit: int = 160) -> str:
    s = " ".join(text.split())
    return s if len(s) <= limit else s[: limit - 1] + "…"


def markdown(rep: dict) -> str:
    lines = [
        "# Crosslink ends that could carry a node reference",
        "",
        "Generated by `python3 -m verify.fullmap_noderefs --md docs/fullmap/noderef-candidates.md` "
        f"from commit `{(rep['source_commit'] or 'local')[:7]}`. It changes no card. See `node-ref-proposal.md`.",
        "",
        f"{rep['crosslinks_checked']} crosslinks with a causal or constraint claim, {rep['ends_checked']} ends.",
        "",
        "| status | ends |",
        "|---|---|",
    ]
    for k, v in rep["ends_by_status"].items():
        lines.append(f"| {k} | {v} |")
    amb = [e for e in rep["ends"] if e["status"] == "ambiguous"]
    res = [e for e in rep["ends"] if e["status"] in ("id-in-text", "exact-name", "near-name")]
    lines += ["", f"## Resolved by exact or near-exact match, not yet written in a file ({len(res)})", ""]
    for e in res:
        lines.append(f"- `{e['crosslink']}` end {e['side']} ({e['field']}): **{e['status']}** → `{e['candidates'][0]}`"
                     + (f" (ratio {e['ratio']})" if "ratio" in e else ""))
    if not res:
        lines.append("None.")
    lines += ["", f"## Ambiguous: a person must choose ({len(amb)})", ""]
    for e in amb:
        lines.append(f"- `{e['crosslink']}` end {e['side']} ({e['field']}): {e['why']}. Candidates: "
                     + ", ".join(f"`{c}`" for c in e["candidates"]) + f". Text: “{e['text']}”")
    if not amb:
        lines.append("None.")
    un = [e for e in rep["ends"] if e["status"] == "unmatched"]
    by_field = Counter(e["field"] for e in un)
    lines += ["", f"## Unmatched ({len(un)} ends)", "",
              "No existing node matches these ends. They need a person to name a node, or a new node, "
              "which this report does not invent.", "",
              "By field: " + ", ".join(f"{k} {v}" for k, v in sorted(by_field.items())), ""]
    by_link = defaultdict(list)
    for e in un:
        by_link[e["crosslink"]].append(e["side"])
    for xl in sorted(by_link):
        lines.append(f"- `{xl}` ends {', '.join(sorted(by_link[xl]))}")
    return "\n".join(lines) + "\n"


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--root", type=Path, default=ROOT)
    parser.add_argument("--json", type=Path, default=None)
    parser.add_argument("--md", type=Path, default=None)
    args = parser.parse_args(argv)
    rep = analyse(args.root.resolve())
    if args.json:
        args.json.parent.mkdir(parents=True, exist_ok=True)
        args.json.write_text(json.dumps(rep, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    if args.md:
        args.md.parent.mkdir(parents=True, exist_ok=True)
        args.md.write_text(markdown(rep), encoding="utf-8")
    summary = {k: v for k, v in rep.items() if k != "ends"}
    print(json.dumps(summary, indent=1))
    return 0


if __name__ == "__main__":
    sys.exit(main())
