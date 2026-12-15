"""Checks for the optional ``plain`` block (plain-English layer).

Rules (see docs/PLAIN.md):
- ``plain`` is optional. Missing blocks are counted and reported as one warning
  per record kind, so legacy records do not break and the output stays short.
  ``python3 -m verify.plain_report --missing`` lists them.
- Schema (schema/plain.schema.json) enforces shape and lengths. These checks add
  what a schema cannot: the wording must not read stronger than the label, and
  every number in the plain text must also appear in the record it summarises.
- All wording checks are warnings. A reviewer decides; they are a first filter,
  not a proof that the text is honest.
"""

from __future__ import annotations

import json
import re

PLAIN_KINDS = ("crosslink", "card", "link", "dial")
PLAIN_FIELDS = ("summary", "says", "evidence", "result", "would_change_mind", "why_matters")

CROSS_LABELS = ("ESTABLISHED", "MAINSTREAM-HYPOTHESIS", "CONJECTURE", "ANALOGY-ONLY")
ALL_LABELS = (
    "ESTABLISHED", "MAINSTREAM-HYPOTHESIS", "CONJECTURE", "ANALOGY-ONLY",
    "REPRODUCED", "DIFFERS", "ROBUST", "KNOWN-MECHANISM", "NOVEL-CANDIDATE",
    "FAILED", "DEAD-END", "INERT-BY-CONSTRUCTION",
    "DERIVED", "DERIVED-UNDER-ASSUMPTION", "IMPORTED", "ASSUMED", "CONTESTED",
)

# Words that claim more than a guess, an analogy, a hypothesis, or a killed card can carry.
STRONG_WORDS = re.compile(
    r"\b(prov(?:es|en|ed|e)|proof|establish(?:es|ed)|confirm(?:s|ed)|demonstrat(?:es|ed)|settled|"
    r"definitely|certain(?:ly)?|undeniabl[ey]|beyond (?:any )?doubt|it is a fact|we know)\b",
    re.IGNORECASE,
)
NEGATION = re.compile(r"(?:\bnot\b|n't\b|\bnever\b|\bno\b|\bwithout\b|\bnor\b|\bnothing\b)[^.;:]{0,40}$", re.IGNORECASE)
NUMBER = re.compile(r"(?<![\w.])\d+(?:\.\d+)?(?![\w])")
# Labels whose plain text must not use strong words (unless negated).
WEAK_LABELS = frozenset({"CONJECTURE", "ANALOGY-ONLY", "MAINSTREAM-HYPOTHESIS", "FAILED", "DEAD-END", "INERT-BY-CONSTRUCTION", "ASSUMED", "CONTESTED", "REPRODUCED"})
WEAK_STATUSES = frozenset({"killed", "retracted", "contested"})


def plain_text(block: dict) -> str:
    return " ".join(str(block.get(key, "")) for key in PLAIN_FIELDS)


def _corpus(document: dict) -> str:
    rest = {key: value for key, value in document.items() if key != "plain"}
    return json.dumps(rest, ensure_ascii=False)


def _norm_number(text: str) -> str:
    return text.replace(",", "")


def check_block(document: dict) -> list[str]:
    """Return human-readable warnings for one record that has a plain block."""
    block = document.get("plain")
    if not isinstance(block, dict):
        return []
    out: list[str] = []
    label = document.get("label")
    status = document.get("status")
    text = plain_text(block)

    if label in WEAK_LABELS or status in WEAK_STATUSES:
        for field in PLAIN_FIELDS:
            value = str(block.get(field, ""))
            for match in STRONG_WORDS.finditer(value):
                before = value[max(0, match.start() - 60):match.start()]
                if NEGATION.search(before):
                    continue
                out.append(
                    f"plain.{field} uses {match.group(0)!r}, which reads stronger than label {label}"
                    + (f" / status {status}" if status in WEAK_STATUSES else "")
                    + "; rephrase or have a reviewer confirm"
                )
                break

    for other in ALL_LABELS:
        if other != label and re.search(rf"(?<![\w-]){re.escape(other)}(?![\w-])", text):
            out.append(f"plain text names label {other}, but the record's label is {label}; plain text should not restate a different label")

    corpus = _norm_number(_corpus(document))
    corpus_numbers = []
    for raw in re.findall(r"(?<![\w.])-?\d+(?:\.\d+)?(?:[eE]-?\d+)?", corpus):
        try:
            corpus_numbers.append(abs(float(raw)))
        except ValueError:
            pass
    missing = []
    for token in NUMBER.findall(text):
        value = _norm_number(token)
        if "." not in value and int(value) <= 10:
            continue
        if value in corpus:
            continue
        # A figure may be a rounding of one in the record (1.1766968 -> 1.18).
        places = len(value.split(".")[1]) if "." in value else 0
        if any(round(n, places) == float(value) or (places and abs(n * 100 - float(value)) < 0.5 * 10 ** -places) for n in corpus_numbers):
            continue
        if value not in missing:
            missing.append(value)
    if missing:
        out.append("plain text has numbers that do not appear in the record: " + ", ".join(missing) + " (no invented figures)")
    return out


LINK_TYPES = ("causes", "constrains", "entails", "same-mathematics", "analogy-only", "co-occurs")


def link_type_warnings(document: dict) -> list[str]:
    """Consistency of the optional link_type tag with the older claim/support tags and the label."""
    lt = document.get("link_type")
    if lt is None:
        return []
    out: list[str] = []
    claim, support, label = document.get("claim"), document.get("support"), document.get("label")
    # constrains is a limit, not a cause: it may have claim=pattern or claim=cause, with no warning either way.
    if lt == "causes" and claim != "cause":
        out.append(f"link_type {lt} but claim is {claim}; a causal link_type needs claim=cause")
    if lt in ("entails", "same-mathematics", "analogy-only", "co-occurs") and claim == "cause":
        if lt == "co-occurs":
            out.append(
                "link_type co-occurs but claim=cause; co-occurs is a dated coincidence with no mechanism shown, "
                "so it should be claim=pattern (use causes or constrains only if a mechanism or bound is stated)"
            )
        else:
            out.append(f"link_type {lt} but claim=cause; a link without a physical mechanism must be claim=pattern")
    if lt == "entails" and support != "mathematics":
        out.append("link_type entails should have support=mathematics (a mathematical consequence, not a mechanism)")
    if lt == "analogy-only" and (support != "analogy" or label != "ANALOGY-ONLY"):
        out.append("link_type analogy-only should go with support=analogy and label ANALOGY-ONLY")
    if lt != "analogy-only" and support == "analogy":
        out.append(f"support=analogy but link_type is {lt}; use analogy-only")
    if lt == "same-mathematics" and support not in ("mathematics", "mechanism"):
        out.append("link_type same-mathematics should have support=mathematics")
    return out
