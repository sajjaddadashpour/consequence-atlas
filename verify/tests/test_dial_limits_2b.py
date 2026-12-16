"""Lock docs/locks/LOCKED_DIAL_LIMITS_2B.md: fixed points for the two dial limits made live in atlas@locked-2026-12-16a."""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "site/engine/parity"))
from eval_ref import OURS, evaluate  # noqa: E402

NEW = ("l.s07g.baryon-silk", "l.s09.q-encounters")


def test_p1_ours_passes_both_new_links():
    ev = evaluate({})
    for link in NEW:
        assert ev["links"][link] == "PASS"
    assert OURS["baryon_asymmetry"] == 1


def test_p3_silk_cut_is_soft():
    # LOCKED_DIAL_LIMITS_2C.md (atlas@locked-2026-12-16b) replaces the hard cut of 2B's P3.
    assert evaluate({"baryon_asymmetry": 5.35})["links"]["l.s07g.baryon-silk"] == "PASS"
    assert evaluate({"baryon_asymmetry": 5.36})["links"]["l.s07g.baryon-silk"] == "CONTESTED"
    ours = evaluate({})
    ev = evaluate({"baryon_asymmetry": 6})
    assert ev["links"]["l.s07g.baryon-silk"] == "CONTESTED"
    assert ev["stages"]["s07g.galaxies"] == "CONTESTED"
    for sid in ("s07.stars", "s08.fusion-hoyle", "s06.chemistry", "s09.planets", "s11.life", "s04.stable-atoms", "s10.records"):
        assert ev["stages"][sid] == ours["stages"][sid], sid


def test_p4_encounters_cut_is_soft():
    assert evaluate({"fluctuation_amplitude": 4.99})["links"]["l.s09.q-encounters"] == "PASS"
    ev = evaluate({"fluctuation_amplitude": 6})
    assert ev["links"]["l.s09.q-encounters"] == "CONTESTED"
    assert ev["links"]["l.s07.q-cooling"] == "PASS"
    assert ev["stages"]["s09.planets"] == "CONTESTED"
    assert ev["stages"]["s07.stars"] == "PASS"
    assert ev["stages"]["s11.life"] != "PASS"
