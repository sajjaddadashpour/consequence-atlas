"""Claims that outrun their source or their test (verify/reach.py)."""

from __future__ import annotations

import json
from pathlib import Path

import pytest
from jsonschema import Draft202012Validator
from ruamel.yaml import YAML

from verify import reach

REPO = Path(__file__).resolve().parents[2]
BUGS = YAML(typ="safe").load((Path(__file__).parent / "fixtures" / "reach_bugs.yaml").read_text(encoding="utf-8"))
APART = {"claim": "linked", "source": "linked", "claim_by": "one reader", "source_by": "another reader"}


def _claim(bug: dict, side: str) -> dict:
    """The claim with its form filled in truthfully, as it stood (before) or as corrected (after)."""
    def pair(item: dict) -> dict:
        out = {"source": item["source"], "claim": item[side]}
        if item.get("bridge"):
            out["bridge"] = item["bridge"]
            needs.append(item["bridge"])
        if side == "after" and item.get("premise"):  # the limit is carried by a premise, not by the sentence
            needs.append(item["premise"])
            out["claim"] = item["source"]
        return out

    needs: list[str] = []
    limits = [{"kind": i["kind"], **pair(i)} for i in bug["limits"]]
    form = {"measured": pair(bug["measured"]), "strength": dict(APART), "limits": limits,
            "none": [k for k in reach.KINDS if k not in {i["kind"] for i in limits}]}
    return {"says": bug[side], "quote": bug["quote"], "needs": needs, "reach": form}


@pytest.mark.parametrize("bug", BUGS, ids=lambda b: b["id"])
def test_a_real_error_stops_and_its_correction_passes(bug):
    assert reach.form_problems(_claim(bug, "before"))
    assert reach.form_problems(_claim(bug, "after")) == []


@pytest.mark.parametrize("bug", [b for b in BUGS if b.get("screen")], ids=lambda b: b["id"])
def test_the_word_screen_still_sees_the_errors_it_saw(bug):
    assert any(f.startswith(bug["screen"]) for f in reach.wording(bug["before"], bug["quote"]))
    assert reach.wording(bug["after"], bug["quote"]) == []


@pytest.fixture
def fair() -> dict:
    return _claim(next(b for b in BUGS if b["id"] == "bits-sent-not-erased"), "after")


@pytest.mark.parametrize("change, says", [
    (lambda c: c.pop("reach"), "missing"),
    (lambda c: c["reach"].pop("measured"), "measured is missing"),
    (lambda c: c["reach"]["none"].remove("where"), "say what limit the source states on 'where'"),
    (lambda c: c["reach"]["limits"][0].update(kind="mood"), "unknown kind"),
    (lambda c: c["reach"]["limits"][0].update(source="the human eye"), "not in the quote"),
    (lambda c: c["reach"]["limits"][0].update(claim="All animals"), "not in the claim"),
    (lambda c: c["reach"]["limits"][0].pop("bridge"), "no premise says why"),
    (lambda c: c["needs"].clear(), "not among the claim's premises"),
    (lambda c: c.update(quote=c["quote"] + ", if the cell is at rest"), "under none, but the quote says 'if'"),
    (lambda c: c["reach"]["strength"].update(claim="causes"), "says 'causes', the source only 'linked'"),
    (lambda c: c["reach"]["strength"].update(source_by="one reader"), "two different readers"),
    (lambda c: c["reach"]["strength"].update(claim="proves"), "not one of"),
])
def test_a_careless_or_untrue_form_stops(fair, change, says):
    assert reach.form_problems(fair) == []
    change(fair)
    assert any(says in b for b in reach.form_problems(fair))


def test_a_limit_from_elsewhere_in_the_paper_is_looked_up(fair):
    fair["reach"]["limits"][0]["quote"] = "in the blowfly eye"
    assert reach.form_problems(fair, lambda q: q in "We measured in the blowfly eye.") == []
    assert any("not in the paper" in b for b in reach.form_problems(fair, lambda q: False))


def test_wording_that_contradicts_its_own_record():
    assert reach.against_result("The new bound cuts the family.", "SURVIVED; it kills 0 of 1,000 members")
    assert reach.against_result("The new bound cuts the family.", "SURVIVED; it kills 40 of 1,000 members") == []
    assert reach.against_result("The new bound removes none of the family.", "it kills 0 of 1,000 members") == []
    assert reach.against_result("Pricing beats banning.", "KILLED (0/6 cells pass)", "KILLED") == []


@pytest.mark.parametrize("claim, source, flagged", [
    ("Chocolate prevents stroke.", "Chocolate intake was associated with stroke.", True),
    ("Chocolate is linked to stroke.", "Chocolate intake was associated with stroke.", False),
    ("The rate is at least 5.", "The rate is at most 5.", True),
])
def test_words_that_claim_more_or_the_opposite(claim, source, flagged):
    assert bool(reach.wording(claim, source)) is flagged


def test_a_test_decides_only_a_claim_about_what_it_measured():
    rec = {"statement": "Cells work near the limit per bit erased.", "verdict": "KILLED",
           "measures": {"claim": "per bit erased", "test": "per bit sent"}}
    assert any("cannot be KILLED" in b for b in reach.measured_problems(rec))
    assert reach.measured_problems({**rec, "verdict": "INCONCLUSIVE"}) == []
    assert reach.measured_problems({**rec, "measures": {**rec["measures"], "bridge": "sending erases one bit"}}) == []
    assert reach.measured_problems({**rec, "measures": {"claim": "per bit erased", "test": "per bit erased"}}) == []
    assert any("not in the statement" in b for b in
               reach.measured_problems({**rec, "measures": {"claim": "heat lost", "test": "heat lost"}}))
    assert reach.measured_problems({"verdict": "KILLED"}) == []


def test_the_schema_knows_the_field():
    schema = json.loads((REPO / "schema" / "attempt.schema.json").read_text(encoding="utf-8"))["properties"]["measures"]
    ok = Draft202012Validator(schema)
    assert ok.is_valid({"claim": "per bit erased", "test": "per bit sent"})
    assert not ok.is_valid({"claim": "per bit erased"})
