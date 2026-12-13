"""Weakest-link report and computed question status (Causal Kernel v0, report mode).

    python3 -m verify.weakest_link            # human-readable report, always exits 0
    python3 -m verify.weakest_link --json     # the same as JSON

Rule: a crosslink's label must be no stronger than the label of any strength-axis record it
depends on. Strength axis (strongest first): ESTABLISHED > MAINSTREAM-HYPOTHESIS > CONJECTURE >
ANALOGY-ONLY, used by crosslinks and attempts. Targets on another axis are mapped by
``verify.validate.dependency_cap``: an atlas link labelled CONJECTURE, DERIVED-UNDER-ASSUMPTION,
CONTESTED or ASSUMED, and a CONJECTURE experiment card, cap at CONJECTURE; a FAILED, DEAD-END or
INERT-BY-CONSTRUCTION card is reported as a dead dependency; DERIVED / IMPORTED links, REPRODUCED
cards and other kinds set no cap and are counted as uncapped cross-axis refs (the one escape hatch
left, printed so its size stays visible in CI).

Which references count as dependencies:
- ``depends_on`` when the card has it (typed, from 2026-12-10 on);
- otherwise the legacy untyped ``a.refs`` + ``b.refs``, minus:
  - every ref of a rival_role=question card (a question hub points at answers; it does not depend
    on them),
  - refs also listed in ``rivals`` (competing answers) or ``illustrates`` (examples).

This module only reports. Typed ``depends_on`` is enforced by ``python3 -m verify`` (and so in CI):
a crosslink stronger than a crosslink or attempt it depends on, or a ``depends_on`` cycle, is an
error there. Legacy untyped refs stay report-only until each field types them.

A question's answers are its rival-set members with rival_role=rival plus every standalone crosslink
(no rival_set) whose ``addresses`` names it.
"""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

from verify.validate import STRENGTH, STRENGTH_RANK, dependency_cap, repo_root, validate_root

RANK = STRENGTH_RANK
EVIDENCE_BACKED = {"ESTABLISHED", "MAINSTREAM-HYPOTHESIS"}


def _refs(doc: dict) -> list[str]:
    out: list[str] = []
    for side in ("a", "b"):
        part = doc.get(side)
        if isinstance(part, dict):
            out.extend(r for r in part.get("refs") or [] if isinstance(r, str))
    return out


def analyse(root: Path) -> dict:
    report = validate_root(root)
    docs = [d for d in report.documents if isinstance(d.document, dict) and isinstance(d.document.get("id"), str)]
    by_id = {d.document["id"]: d for d in docs}
    crosslinks = [d for d in docs if d.kind == "crosslink" and not d.path.startswith("examples/")]

    flags, dead, hub_skipped, cross_axis, capped, typed = [], [], 0, 0, 0, 0
    for d in crosslinks:
        doc = d.document
        label = doc.get("label")
        if label not in RANK:
            continue
        if isinstance(doc.get("depends_on"), list):
            deps = [r for r in doc["depends_on"] if isinstance(r, str)]
            typed += 1
        elif doc.get("rival_role") == "question":
            hub_skipped += len(_refs(doc))
            continue
        else:
            skip = set(doc.get("rivals") or []) | {
                i.get("ref") for i in doc.get("illustrates") or [] if isinstance(i, dict)
            }
            deps = [r for r in _refs(doc) if r not in skip]
        for ref in deps:
            target = by_id.get(ref)
            if target is None:
                continue
            t_label = target.document.get("label")
            mode, cap = dependency_cap(target.kind, t_label)
            is_typed = isinstance(doc.get("depends_on"), list)
            if mode == "none":
                cross_axis += 1
                continue
            if mode == "dead":
                dead.append({"card": doc["id"], "label": label, "depends_on": ref, "its_label": t_label,
                             "typed": is_typed, "path": d.path})
                continue
            if target.kind not in ("crosslink", "attempt"):
                capped += 1
            if RANK[label] > RANK[cap]:
                flags.append({"card": doc["id"], "label": label, "depends_on": ref, "its_label": t_label,
                              "cap": cap, "typed": is_typed, "path": d.path})

    # cross-question structure: unifier clusters (shares_mechanism) and strains.
    # Sharing a mechanism is not transitive: A-B via one mechanism and B-C via another do not make
    # A and C partners. So the graph is split by mechanism text first (the text is the mechanism's
    # identity) and a cluster is a connected component of the answers that state that one text.
    # The link is read as undirected; if the two sides of a pair word it differently (validate
    # warns about that) the text on the lexicographically smaller card id is used, so a pair is
    # never counted under two mechanisms. One answer can sit in several clusters (one per mechanism).
    pair_mechanism: dict[tuple[str, str], str] = {}
    for d in crosslinks:
        for sm in d.document.get("shares_mechanism") or []:
            if isinstance(sm, dict) and sm.get("ref") in by_id:
                a, b = d.document["id"], sm["ref"]
                key = (min(a, b), max(a, b))
                if a == key[0] or key not in pair_mechanism:
                    pair_mechanism[key] = sm.get("mechanism") or ""
    by_mechanism: dict[str, dict[str, set]] = {}
    for (a, b), mech in pair_mechanism.items():
        graph = by_mechanism.setdefault(mech, {})
        graph.setdefault(a, set()).add(b)
        graph.setdefault(b, set()).add(a)
    clusters = []
    for mech in sorted(by_mechanism):
        graph, seen = by_mechanism[mech], set()
        for start in sorted(graph):
            if start in seen:
                continue
            stack, comp = [start], set()
            while stack:
                x = stack.pop()
                if x in comp:
                    continue
                comp.add(x)
                stack.extend(graph.get(x, ()))
            seen |= comp
            qs = sorted({by_id[c].document.get("rival_set") for c in comp if by_id[c].document.get("rival_set")})
            clusters.append({"answers": sorted(comp), "questions": qs, "mechanism": mech})
    clusters.sort(key=lambda c: (c["answers"], c["mechanism"]))
    strains = []
    for d in crosslinks:
        for stn in d.document.get("strains") or []:
            if isinstance(stn, dict):
                strains.append({"answer": d.document["id"], "of": d.document.get("rival_set"),
                                "question": stn.get("question"), "effect": stn.get("effect"), "size": stn.get("size")})

    questions = []
    for q in (d for d in docs if d.kind == "question"):
        qid = q.document["id"]
        rivals = answers_for(qid, [d.document for d in crosslinks])
        questions.append({"id": qid, "asks": q.document.get("asks"), "statement": q.document.get("statement"),
                          "status": question_status(rivals), "answers": len(rivals)})
    return {"clusters": clusters, "strains": strains, "flags": flags, "dead_dependencies": dead, "hub_refs_skipped": hub_skipped,
            "cross_axis_refs": cross_axis, "cross_axis_capped": capped, "typed_cards": typed, "questions": sorted(questions, key=lambda x: x["id"])}


def answers_for(qid: str, crosslinks: list[dict]) -> list[dict]:
    """Rival-set members with rival_role=rival, plus standalone cards that address the question."""
    out = []
    for doc in crosslinks:
        if doc.get("rival_set") == qid:
            if doc.get("rival_role") == "rival":
                out.append(doc)
        elif doc.get("rival_set") is None and doc.get("addresses") == qid:
            out.append(doc)
    return out


def question_status(rivals: list[dict]) -> str:
    """contested: two or more evidence-backed answers. answered: exactly one evidence-backed answer and it
    is ESTABLISHED. open: everything else. Ruling rivals out never answers a question by itself."""
    backed = [r for r in rivals if r.get("label") in EVIDENCE_BACKED]
    if len(backed) >= 2:
        return "contested"
    if len(backed) == 1 and backed[0].get("label") == "ESTABLISHED":
        return "answered"
    return "open"


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description="Weakest-link report (report only).")
    ap.add_argument("--json", action="store_true")
    ap.add_argument("--root", type=Path, default=repo_root())
    args = ap.parse_args(argv)
    result = analyse(args.root)
    if args.json:
        print(json.dumps(result, indent=2, ensure_ascii=False))
        return 0
    print(f"question-hub refs skipped (addresses, not dependencies): {result['hub_refs_skipped']}")
    print(f"cross-axis refs capped (unsure atlas links, CONJECTURE cards): {result['cross_axis_capped']}")
    print(f"cross-axis refs uncapped (DERIVED/IMPORTED links, REPRODUCED cards, other kinds): {result['cross_axis_refs']}")
    print(f"cards with typed depends_on: {result['typed_cards']}")
    print(f"weakest-link flags: {len(result['flags'])}")
    for f in result["flags"]:
        kind = "typed" if f["typed"] else "untyped refs"
        cap = "" if f["cap"] == f["its_label"] else f", caps at {f['cap']}"
        print(f"  {f['card']} ({f['label']}) -> {f['depends_on']} ({f['its_label']}{cap}) [{kind}] {f['path']}")
    print(f"dependencies on failed / dead-end / inert cards: {len(result['dead_dependencies'])}")
    for f in result["dead_dependencies"]:
        kind = "typed" if f["typed"] else "untyped refs"
        print(f"  {f['card']} ({f['label']}) -> {f['depends_on']} ({f['its_label']}) [{kind}] {f['path']}")
    multi = [c for c in result["clusters"] if len(c["questions"]) > 1]
    print(f"unifier clusters (shares_mechanism across 2+ questions): {len(multi)}")
    for c in multi:
        print(f"  {' + '.join(c['answers'])}  ->  answers {', '.join(c['questions'])}")
        print(f"      mechanism: {c['mechanism'][:110]}{'...' if len(c['mechanism']) > 110 else ''}")
    print(f"cross-question strains: {len(result['strains'])}")
    for s_ in result["strains"]:
        print(f"  {s_['answer']} (answer to {s_['of']}) strains {s_['question']} [{s_['effect']}]: {s_['size']}")
    counts: dict[str, int] = {}
    for q in result["questions"]:
        counts[q["status"]] = counts.get(q["status"], 0) + 1
    print(f"questions: {len(result['questions'])} " + ", ".join(f"{k} {v}" for k, v in sorted(counts.items())))
    for q in result["questions"]:
        print(f"  {q['status']:<9} {q['asks']:<8} {q['id']}: {q['statement']}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
