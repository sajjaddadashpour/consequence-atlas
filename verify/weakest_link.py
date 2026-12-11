"""Weakest-link report and computed question status (Causal Kernel v0, report mode).

    python3 -m verify.weakest_link            # human-readable report, always exits 0
    python3 -m verify.weakest_link --json     # the same as JSON

Rule: a crosslink's label must be no stronger than the label of any strength-axis record it
depends on. Strength axis (strongest first): ESTABLISHED > MAINSTREAM-HYPOTHESIS > CONJECTURE >
ANALOGY-ONLY, used by crosslinks and attempts. Atlas links use a different axis (provenance:
DERIVED, IMPORTED, ...) and experiment cards use the promotion ladder, so references to those are
not compared; they are counted as cross-axis.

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

from verify.validate import STRENGTH, STRENGTH_RANK, repo_root, validate_root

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

    flags, hub_skipped, cross_axis, typed = [], 0, 0, 0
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
            if target.kind not in ("crosslink", "attempt") or t_label not in RANK:
                cross_axis += 1
                continue
            if RANK[label] > RANK[t_label]:
                flags.append({"card": doc["id"], "label": label, "depends_on": ref, "its_label": t_label,
                              "typed": isinstance(doc.get("depends_on"), list), "path": d.path})

    questions = []
    for q in (d for d in docs if d.kind == "question"):
        qid = q.document["id"]
        rivals = answers_for(qid, [d.document for d in crosslinks])
        questions.append({"id": qid, "asks": q.document.get("asks"), "statement": q.document.get("statement"),
                          "status": question_status(rivals), "answers": len(rivals)})
    return {"flags": flags, "hub_refs_skipped": hub_skipped, "cross_axis_refs": cross_axis,
            "typed_cards": typed, "questions": sorted(questions, key=lambda x: x["id"])}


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
    print(f"cross-axis refs not compared (atlas links, experiment cards): {result['cross_axis_refs']}")
    print(f"cards with typed depends_on: {result['typed_cards']}")
    print(f"weakest-link flags: {len(result['flags'])}")
    for f in result["flags"]:
        kind = "typed" if f["typed"] else "untyped refs"
        print(f"  {f['card']} ({f['label']}) -> {f['depends_on']} ({f['its_label']}) [{kind}] {f['path']}")
    counts: dict[str, int] = {}
    for q in result["questions"]:
        counts[q["status"]] = counts.get(q["status"], 0) + 1
    print(f"questions: {len(result['questions'])} " + ", ".join(f"{k} {v}" for k, v in sorted(counts.items())))
    for q in result["questions"]:
        print(f"  {q['status']:<9} {q['asks']:<8} {q['id']}: {q['statement']}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
