"""The gate for outside papers (tools/paper_gate.py): each rule stops the error it is there for."""

from __future__ import annotations

import copy
import sys
from pathlib import Path

import pytest

REPO = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(REPO / "tools"))

import paper_gate as gate  # noqa: E402

LEAN = "theorem bound (x : Nat) : x < x + 1 := Nat.lt_succ_self x\nprivate theorem hidden : True := trivial\n"
TEXT = "We show that the cost is at least 13.66 on every star."
SOURCES = {"s": {"title": "T", "authors": ["A. One", "B. Two"], "year": 2026, "identifier": "arxiv:2612.00001"}}


def _sealed(rec: dict, card: dict, lean: str = LEAN) -> None:
    for c in rec["claims"]:
        c["read"] = {"by": "reader", "seal": gate.seal(c, lean)}
    rec["card_read"] = {"by": "reader", "seal": gate.card_seal(card)}


@pytest.fixture
def good() -> tuple[dict, dict]:
    claim = {"id": "c1", "says": "The cost is at least 13.66.", "quote": "the cost is at least 13.66", "where": "p. 1",
             "how": "proved", "theorems": ["bound"], "needs": ["Premise: a star."]}
    rec = {"paper": {"arxiv": "2612.00001", "title": "T", "first_author": "A. One", "year": 2026, "source": "s"},
           "extracted_by": "me", "lean": "X.lean", "card": "x.a.b", "claims": [claim]}
    card = {"id": "x.a.b", "connection": "The cost is at least 13.66.", "label": "CONJECTURE", "sources": ["s"],
            "notes": "Premise: a star. More.", "plain": {"summary": "It costs about 13.66."}}
    _sealed(rec, card)
    return rec, card


def _run(rec, card, lean=LEAN, text=TEXT, sources=SOURCES):
    return gate.check(rec, card, sources, lean, text)


def test_a_clean_record_passes(good):
    assert _run(*good) == []


@pytest.mark.parametrize("field, value, says", [
    ("connection", "The cost is at least 13.66. It holds for real cells.", "not exactly the claims"),
    ("connection", "The cost is at most 13.66.", "not exactly the claims"),
    ("label", "ESTABLISHED", "enters at CONJECTURE"),
    ("notes", "More.", "leave out a premise"),
    ("sources", [], "does not cite the paper"),
    ("plain", {"summary": "It costs about 14.66."}, "a number no claim has: 14.66"),
])
def test_card_errors_stop_even_when_resealed(good, field, value, says):
    rec, card = good
    card[field] = value
    _sealed(rec, card)
    assert any(says in b for b in _run(rec, card))


@pytest.mark.parametrize("field, value, says", [
    ("theorems", ["hidden"], "no public theorem"),
    ("theorems", [], "names no theorem"),
    ("quote", "the cost is zero", "quote is not in the paper"),
    ("needs", [], "lists no premise"),
    ("how", "trusted", "how must be one of"),
])
def test_claim_errors_stop_even_when_resealed(good, field, value, says):
    rec, card = good
    rec["claims"][0][field] = value
    _sealed(rec, card)
    assert any(says in b for b in _run(rec, card))


def test_any_edit_after_the_reading_asks_for_a_new_one(good):
    rec, card = good
    assert any("c1: changed since" in b for b in _run(rec, card, lean=LEAN.replace("x + 1", "x + 2")))
    worded = copy.deepcopy(card)
    worded["plain"]["summary"] = "It never costs about 13.66."
    assert _run(rec, worded) == ["card changed since the second reader read it"]
    confirmed = {**card, "confirmed": [{"team": "claude"}]}
    assert _run(rec, confirmed) == []


def test_the_extractor_cannot_be_the_second_reader(good):
    rec, card = good
    rec["claims"][0]["read"]["by"] = rec["card_read"]["by"] = "me"
    assert len([b for b in _run(rec, card) if "second reader" in b]) == 2


def test_the_source_must_be_the_paper(good):
    rec, card = good
    wrong = {"s": {**SOURCES["s"], "authors": ["B. Two", "A. One"]}}
    assert any("first author" in b for b in _run(rec, card, sources=wrong))
    assert any("not in sources.json" in b for b in _run(rec, card, sources={}))
    assert any("not found" in b for b in _run(rec, None))
