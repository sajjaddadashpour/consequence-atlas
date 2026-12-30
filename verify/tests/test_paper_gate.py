"""The gate for outside papers (tools/paper_gate.py): each rule stops the error it is there for."""

from __future__ import annotations

import copy
import subprocess
import sys
from pathlib import Path

import pytest

REPO = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(REPO / "tools"))

import paper_gate as gate

LEAN = "theorem bound (x : Nat) : x < x + 1 := Nat.lt_succ_self x\nprivate theorem hidden : True := trivial\n"
TEXT = "We show that the cost is at least 13.66 on every star."
SOURCES = {"s": {"title": "T", "authors": ["A. One", "B. Two"], "year": 2026, "identifier": "arxiv:2612.00001"}}


def _sealed(rec: dict, card: dict, lean: str = LEAN) -> None:
    for c in rec["claims"]:
        c["read"] = {"by": "reader", "seal": gate.seal(c, lean)}
    rec["card_read"] = {"by": "reader", "seal": gate.card_seal(card, rec.get("rejected"))}


@pytest.fixture
def good() -> tuple[dict, dict]:
    claim = {"id": "c1", "says": "The cost is at least 13.66.", "quote": "the cost is at least 13.66", "where": "p. 1",
             "how": "proved", "theorems": ["bound"], "needs": ["Premise: a star."],
             "reach": {"measured": {"claim": "cost", "source": "cost"}, "limits": [],
                       "none": ["where", "who", "when", "condition", "certainty"],
                       "strength": {"claim": "describes", "source": "describes", "claim_by": "r1", "source_by": "r2"}}}
    rec = {"paper": {"arxiv": "2612.00001", "title": "T", "first_author": "A. One", "year": 2026, "source": "s"},
           "extracted_by": "me", "lean": "X.lean", "card": "x.a.b", "claims": [claim], "rejected": []}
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


def _disputed(good):
    rec, card = good
    rec["rejected"] = [{"id": "r1", "says": "The paper also says there is no floor.", "quote": "on every star",
                        "where": "p. 2", "contradicts": ["c1"], "plain": "The paper says otherwise in one place."}]
    card["notes"] += " The paper also says there is no floor."
    card["plain"]["result"] = "It holds. The paper says otherwise in one place."
    return rec, card


def test_a_contradicting_claim_shown_on_the_card_passes(good):
    rec, card = _disputed(good)
    _sealed(rec, card)
    assert _run(rec, card) == []


def test_a_card_may_not_hide_a_contradicting_claim(good):
    rec, card = _disputed(good)
    shown = copy.deepcopy(card)
    card["notes"] = "Premise: a star. More."
    _sealed(rec, card)
    assert any("notes hide it" in b for b in _run(rec, card))
    shown["plain"]["result"] = "It holds."
    _sealed(rec, shown)
    assert any("plain text hides it" in b for b in _run(rec, shown))
    assert any("plain text hides it" in b for b in gate.check(rec, shown, SOURCES, LEAN, TEXT, known={"c1"}))


def test_a_refused_claim_that_contradicts_nothing_still_stands_in_the_notes(good):
    rec, card = _disputed(good)
    rec["rejected"][0] |= {"contradicts": [], "plain": ""}
    _sealed(rec, card)
    assert _run(rec, card) == []
    card["notes"] = "Premise: a star. More."
    _sealed(rec, card)
    assert any("notes hide it" in b for b in _run(rec, card))


@pytest.mark.parametrize("change, says", [
    (lambda rec: rec.pop("rejected"), "no list of rejected"),
    (lambda rec: rec["rejected"][0].pop("contradicts"), "contradicts must list"),
    (lambda rec: rec["rejected"][0].update(contradicts=["c9"]), "not a claim here"),
    (lambda rec: rec["rejected"][0].update(quote="never written"), "quote is not in the paper"),
    (lambda rec: rec["rejected"][0].update(where=""), "where is empty"),
])
def test_the_list_of_refused_claims_is_complete_and_true(good, change, says):
    rec, card = _disputed(good)
    change(rec)
    _sealed(rec, card)
    assert any(says in b for b in _run(rec, card))


def test_dropping_a_refused_claim_after_the_reading_asks_for_a_new_one(good):
    rec, card = _disputed(good)
    _sealed(rec, card)
    rec["rejected"] = []
    assert any("card changed since" in b for b in _run(rec, card))


def test_a_card_already_let_in_may_change_label_but_not_its_claims(good):
    rec, card = good
    card["label"] = "SUPPORTED"
    later = lambda: gate.check(rec, card, SOURCES, LEAN, TEXT, known={"c1"})
    assert later() == []
    card["connection"] = "The cost is at least 14."
    assert any("not exactly the claims" in b for b in later())


def test_only_a_record_on_the_base_branch_counts_as_let_in(tmp_path):
    def git(*args):
        subprocess.run(["git", "-C", str(tmp_path), "-c", "user.name=t", "-c", "user.email=t@t", *args], check=True)

    old, new = tmp_path / "old.yaml", tmp_path / "new.yaml"
    old.write_text("a: 1", encoding="utf-8")
    git("init", "-q")
    git("add", ".")
    git("commit", "-qm", "base")
    new.write_text("a: 1", encoding="utf-8")
    assert gate.on_base(tmp_path, "HEAD", old)
    assert not gate.on_base(tmp_path, "HEAD", new)
    with pytest.raises(subprocess.CalledProcessError):
        gate.on_base(tmp_path, "no-such-branch", old)


def _measured(good, **claim):
    rec, card = good
    rec["claims"][0].pop("theorems")
    rec["claims"][0].update({"needs": ["Premise: a star.", "Not checked: the data."], **claim})
    card["connection"] = rec["claims"][0]["says"]
    card["notes"] = "Premise: a star. Not checked: the data."
    return rec, card


SCRIPT = {"s.py": ("print('cost 13.7')", "cost 13.7\n")}


def _measured_problems(rec, card, scripts=SCRIPT):
    claim = rec["claims"][0]
    claim["read"] = {"by": "reader", "seal": gate.seal(claim, LEAN, scripts.get("s.py", ("", ""))[0])}
    rec["card_read"] = {"by": "reader", "seal": gate.card_seal(card, rec.get("rejected"))}
    return gate.check(rec, card, SOURCES, LEAN, TEXT, scripts=scripts)


def test_a_sourced_claim_holds_only_the_quotes_numbers(good):
    rec, card = _measured(good, how="sourced")
    assert _measured_problems(rec, card) == []
    rec["claims"][0]["says"] = card["connection"] = "The cost is at least 13.66, plus or minus 2."
    assert any("the quote does not have: 2" in b for b in _measured_problems(rec, card))


def test_a_sourced_claim_says_what_was_not_checked(good):
    rec, card = _measured(good, how="sourced", needs=["Premise: a star."])
    assert any("what was not checked" in b for b in _measured_problems(rec, card))


def test_a_modelled_claim_is_rerun(good):
    rec, card = _measured(good, how="modelled", rerun="s.py", result=["cost 13.7"], says="The cost is 13.7, not 13.66.")
    assert _measured_problems(rec, card) == []
    assert any("does not print" in b for b in _measured_problems(rec, card, {"s.py": ("x", "cost 13.8\n")}))
    assert any("script fails" in b for b in _measured_problems(rec, card, {}))
    rec["claims"][0]["says"] = card["connection"] = "The cost is 13.9, not 13.66."
    assert any("neither the quote nor the script has: 13.9" in b for b in _measured_problems(rec, card))


def test_a_changed_script_asks_for_a_new_reading(good):
    rec, card = _measured(good, how="modelled", rerun="s.py", result=["cost 13.7"], says="The cost is 13.7, not 13.66.")
    assert _measured_problems(rec, card) == []
    edited = {"s.py": ("print('cost 13.7')  # typed in", "cost 13.7\n")}
    assert any("changed since" in b for b in gate.check(rec, card, SOURCES, LEAN, TEXT, scripts=edited))


def test_only_a_plain_script_in_the_checks_folder_runs(tmp_path):
    folder = tmp_path / gate.CHECKS
    folder.mkdir(parents=True)
    (folder / "ok.py").write_text("print('cost 1')", encoding="utf-8")
    (folder / "bad.py").write_text("print('cost 1'); raise SystemExit(1)", encoding="utf-8")
    (tmp_path / "out.py").write_text("print('cost 1')", encoding="utf-8")
    assert gate.rerun(tmp_path, "ok.py")[1].strip() == "cost 1"
    assert gate.rerun(tmp_path, "bad.py")[1] == ""
    assert gate.rerun(tmp_path, "../../out.py") == ("", "")
    assert gate.rerun(tmp_path, None) == ("", "")


def test_a_new_claim_needs_its_reach_form_and_an_old_one_keeps_its_seal(good):
    rec, card = good
    claim = rec["claims"][0]
    before = gate.seal(claim, LEAN)
    form = claim.pop("reach")
    assert gate.seal(claim, LEAN) != before
    _sealed(rec, card)
    assert any("c1: reach: missing" in b for b in _run(rec, card))
    assert gate.check(rec, card, SOURCES, LEAN, TEXT, known={"c1"}) == []
    claim["reach"] = {**form, "strength": {**form["strength"], "claim": "causes"}}
    _sealed(rec, card)
    for known in (None, {"c1"}):
        assert any("the source only 'describes'" in b for b in gate.check(rec, card, SOURCES, LEAN, TEXT, known=known))


def test_a_claim_added_to_a_record_already_let_in_needs_its_form(good, tmp_path):
    rec, card = good
    old = rec["claims"][0]
    old.pop("reach")
    path = tmp_path / "r.yaml"
    path.write_text("claims:\n- id: c1\n", encoding="utf-8")
    for args in (["init", "-q"], ["add", "."], ["commit", "-qm", "base"]):
        subprocess.run(["git", "-C", str(tmp_path), "-c", "user.name=t", "-c", "user.email=t@t", *args], check=True)
    known = gate.base_claims(tmp_path, "HEAD", path)
    assert known == {"c1"}
    assert gate.base_claims(tmp_path, "HEAD", tmp_path / "new.yaml") is None
    rec["claims"].append({**copy.deepcopy(old), "id": "c2"})
    card["connection"] = " ".join([card["connection"]] * 2)
    _sealed(rec, card)
    assert [b for b in gate.check(rec, card, SOURCES, LEAN, TEXT, known=known) if "reach" in b] == [
        "c2: reach: missing; say what was measured and which limits the source states"]
