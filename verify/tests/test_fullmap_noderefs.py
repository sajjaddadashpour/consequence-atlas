"""The node-ref report is a read-only count over the existing files."""

from __future__ import annotations

from functools import lru_cache
from pathlib import Path

from verify.fullmap_noderefs import analyse, markdown
from verify.gen_fullmap import build_fullmap

REPO = Path(__file__).resolve().parents[2]


@lru_cache(maxsize=1)
def _report():
    return analyse(REPO)


def test_every_end_has_exactly_one_status():
    rep = _report()
    assert rep["ends_checked"] == 2 * rep["crosslinks_checked"]
    assert sum(rep["ends_by_status"].values()) == rep["ends_checked"]
    assert rep["ends_not_structured"] == rep["ends_checked"] - rep["ends_already_structured"]
    assert rep["crosslinks_checked"] == sum(rep["by_class"].values())


def test_only_causal_and_constraint_crosslinks_are_checked():
    doc = build_fullmap(REPO)
    n = sum(1 for x in doc["nodes"] if x["kind"] == "crosslink" and x["claim_class"] in ("causal", "constraint"))
    assert _report()["crosslinks_checked"] == n


def test_candidates_are_real_node_ids():
    ids = {x["id"] for x in build_fullmap(REPO)["nodes"]}
    for end in _report()["ends"]:
        for cand in end["candidates"]:
            assert cand in ids and cand != end["crosslink"]
        if end["status"] in ("structured", "id-in-text", "exact-name", "near-name"):
            assert len(end["candidates"]) >= 1
        if end["status"] in ("id-in-text", "exact-name", "near-name"):
            assert len(end["candidates"]) == 1


def test_report_is_deterministic_and_lists_ambiguous_ends():
    rep = _report()
    assert markdown(rep) == markdown(rep)
    for end in rep["ends"]:
        if end["status"] == "ambiguous":
            assert end["crosslink"] in markdown(rep)
