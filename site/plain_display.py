"""Plain-English display for records.

Two things live here, and neither is written per card:

1. ``status_sentence``: one fixed sentence per label (and per status), built from
   the label meanings in README.md, docs/CARD_SCHEMA_v0.md and schema/label.schema.json.
   It states how far the record has got, in everyday words. It can never read
   stronger than the label because it is looked up from the label.
2. ``display_name``: a readable title for an experiment card, from the card's own id
   slug (``c.v3o.071.gauge-fitness.sf-temp`` -> ``Gauge fitness, with only "temp" changed``).

The per-card text is the optional ``plain`` block in the record itself.
"""

from __future__ import annotations

CROSSLINK_STATUS = {
    "ESTABLISHED": "This is treated as established. Published sources listed on this card back it, and it holds only as far as the card states.",
    "MAINSTREAM-HYPOTHESIS": "This is a hypothesis that appears in the mainstream scientific literature. It is not settled.",
    "CONJECTURE": "This is a guess we have not confirmed. It is here so it can be tested or ruled out.",
    "ANALOGY-ONLY": "This is a resemblance between two things, not an explanation. Nothing here says one causes the other.",
}

CROSSLINK_STATE = {
    "contested": "Researchers disagree about this. The disagreement is recorded here, not hidden.",
    "retracted": "This card was withdrawn. It is kept so the history is visible. Do not rely on it.",
    "killed": "This card was tried and did not hold up, or was ruled out. It is kept so the attempt stays on the map. Do not rely on it.",
}

CARD_STATUS = {
    "CONJECTURE": "This is a claim recorded by an agent that no independent check has confirmed yet. It comes from a toy simulation, not from the real universe.",
    "REPRODUCED": "A rerun matched the original numbers. That only shows the result repeats in this toy simulation. It says nothing yet about the real universe.",
    "DIFFERS": "In this toy simulation the changed version differed clearly from its fair control. That is a statistical difference only, not an explanation.",
    "ROBUST": "In this toy simulation the difference held at half size and at double size. That is a stronger simulation result, but it is still not a claim about the real universe.",
    "KNOWN-MECHANISM": "A robust simulation effect that matches a mechanism physicists already know. It is not new physics.",
    "NOVEL-CANDIDATE": "A robust simulation effect that matches no known mechanism in our library. It needs human and Physicist review before anyone calls it new.",
    "FAILED": "We tested this and the prediction we locked in advance was not met. The failure is kept on the map on purpose.",
    "DEAD-END": "This line of attack was abandoned, with a reason. It is kept so nobody repeats it blind.",
    "INERT-BY-CONSTRUCTION": "The comparison run was identical to the main run by construction, so this test could not show anything either way.",
}
CARD_LEGACY = "This is a legacy record: its control run was not done, so treat the result as unverified."

LINK_STATUS = {
    "DERIVED": "This step is derived from the rules, with its sources listed.",
    "DERIVED-UNDER-ASSUMPTION": "This step is derived, but only if the assumptions listed on the card hold.",
    "IMPORTED": "This step is taken from published work, which the card cites. We did not re-derive it here.",
    "ASSUMED": "This step is assumed, and labelled as an assumption.",
    "CONJECTURE": "This step is a guess, not yet derived or taken from a source.",
    "CONTESTED": "People disagree about this step. The disagreement is marked, not hidden.",
}


LINK_TYPE_SENTENCE = {
    "causes": "What it says: something in {a} produces something in {b}.",
    "constrains": "What it says: something in {a} limits what is possible in {b}. It is a limit, not the whole cause.",
    "entails": "What it says: {b} follows mathematically from {a}, the way a theorem follows from its starting assumptions. No process running in time is claimed.",
    "same-mathematics": "What it says: {a} and {b} follow the same mathematics. Neither is said to cause the other.",
    "analogy-only": "What it says: {a} and {b} resemble each other. No shared mechanism or shared mathematics is claimed.",
    "co-occurs": "What it says: {a} and {b} happen together in the record; no mechanism shown.",
}


def claim_sentence(record: dict) -> str:
    a, b = record.get("a_field"), record.get("b_field")
    if not a or not b:
        return ""
    lt = record.get("link_type")
    if lt in LINK_TYPE_SENTENCE:
        return LINK_TYPE_SENTENCE[lt].format(a=a, b=b)
    if record.get("claim") == "cause":
        return f"What it claims: something in {a} produces or constrains something in {b}."
    if record.get("claim") == "pattern":
        return f"What it claims: {a} and {b} share a form. It does not claim that either causes the other."
    return ""


def status_sentences(record: dict) -> list[str]:
    """Plain sentences for the top of a record, strongest caveat last."""
    kind = record.get("type")
    label = record.get("label")
    out: list[str] = []
    if kind == "crosslink":
        out.append(CROSSLINK_STATUS.get(label, ""))
        claim = claim_sentence(record)
        if claim:
            out.append(claim)
        state = CROSSLINK_STATE.get(record.get("status") or "")
        if state:
            out.append(state)
    elif kind == "link":
        out.append(LINK_STATUS.get(label, ""))
        if record.get("status") == "contested" and label != "CONTESTED":
            out.append(CROSSLINK_STATE["contested"])
    else:
        out.append(CARD_STATUS.get(label, ""))
        if record.get("legacy"):
            out.append(CARD_LEGACY)
    return [s for s in out if s]


def display_name(record: dict) -> str | None:
    """Readable title for an experiment card from its own id slug."""
    if record.get("type") != "card":
        return None
    parts = str(record.get("id", "")).split(".")
    if len(parts) < 4 or parts[0] != "c":
        return None
    slug = parts[3].replace("-", " ")
    title = slug[:1].upper() + slug[1:]
    if len(parts) >= 5 and parts[4].startswith("sf-"):
        return f"{title}, with only \u201c{parts[4][3:]}\u201d changed"
    return title
