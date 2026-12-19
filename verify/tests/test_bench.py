"""Tests for the candidate test bench (bench/)."""

from __future__ import annotations

from itertools import product

from bench import core, generate, validate


def test_bench_files_valid_and_calibrated():
    problems, _ = validate.check()
    assert problems == []


def test_every_killed_attempt_fails_for_recorded_reason():
    ledger = core.load_ledger()
    _, ingredients = core.load_catalog()
    by_id = {i["id"]: i for i in ingredients}
    for cand in core.load_candidates():
        expect = cand.get("expect") or {}
        result = core.screen(core.build_candidate(cand, by_id).props, ledger, set(cand["scope"]))
        for cid in expect.get("fails") or {}:
            assert result.results[cid] == core.FAIL, (cand["id"], cid)
        if expect.get("no_hard_fails"):
            assert result.hard_fails == [], cand["id"]


def test_fail_needs_all_inputs():
    c = {"id": "c.x", "tier": "hard", "sector": "gravity",
         "check": {"all": [{"path": "a.b", "equals": 1}, {"path": "a.c", "equals": 2}]}}
    assert core.evaluate(c, {"a.b": 0}) == core.UNDECIDED
    assert core.evaluate(c, {"a.b": 0, "a.c": 2}) == core.FAIL
    assert core.evaluate(c, {"a.b": 1, "a.c": 2}) == core.PASS
    guarded = dict(c, applies_if={"path": "g.on", "equals": True})
    assert core.evaluate(guarded, {"g.on": False, "a.b": 0, "a.c": 0}) == core.NA
    assert core.evaluate(guarded, {"a.b": 0, "a.c": 0}) == core.UNDECIDED
    assert core.evaluate(c, {"a.b": 0, "a.c": 0}, scope={"quantum"}) == core.OOS


def test_pruned_search_matches_brute_force():
    """On a cut-down catalog (two options per slot, plus the killers), pruning finds the same survivors."""
    ledger = core.load_ledger()
    slots, ingredients = core.load_catalog()
    order = generate.generative_slots(slots, ingredients)
    keep = {i["id"] for _, opts in order for i in opts[:2]}
    small = [i for i in ingredients if i["id"] in keep]
    run = generate.exhaustive(ledger, slots, small)
    small_order = generate.generative_slots(slots, small)
    brute = []
    for combo in product(*(opts for _, opts in small_order)):
        built = core.merge(list(combo))
        if built.conflicts:
            continue
        if not core.screen(built.props, ledger).hard_fails:
            brute.append([i["id"] for i in combo])
    assert sorted(s["ingredients"] for s in run["survivors"]) == sorted(brute)
    assert run["survived"] + run["failed"] + run["incoherent"] == run["space"]


def test_report_is_current():
    import tempfile
    from pathlib import Path
    from bench.report import write_report

    with tempfile.TemporaryDirectory() as tmp:
        fresh = write_report(Path(tmp) / "REPORT.md").read_text(encoding="utf-8")
    assert fresh == (core.BENCH / "REPORT.md").read_text(encoding="utf-8"), "run: python3 -m bench report"


def test_alpha_check_follows_measured_uncertainty():
    """c.alpha-value rejects near-miss numerology (Wyler) and accepts every precise measurement.

    Values: CODATA 2022 137.035999177(21); cesium (Parker 2018) 137.035999046(27);
    rubidium (Morel 2020) 137.035999206(11); electron magnetic moment (Fan 2023) 137.035999166(15).
    """
    import math

    ledger = {c["id"]: c for c in core.load_ledger()}
    check = ledger["c.alpha-value"]

    def verdict(inverse_alpha):
        props = {"constants.alpha_predicted": True, "constants.inverse_alpha": inverse_alpha}
        return core.evaluate(check, props)

    for measured in (137.035999177, 137.035999046, 137.035999206, 137.035999166):
        assert verdict(measured) == core.PASS, measured

    wyler = 1 / (9 / (8 * math.pi ** 4) * (math.pi ** 5 / (2 ** 4 * math.factorial(5))) ** 0.25)
    assert abs(wyler - 137.0360824) < 1e-6
    assert verdict(wyler) == core.FAIL
    for numerology in (136.0, 137.0, 137.036):
        assert verdict(numerology) == core.FAIL, numerology

    low, high = check["check"]["between"]
    assert high - low < 1e-6, "band must stay near the measured spread, not thousands of uncertainties wide"
