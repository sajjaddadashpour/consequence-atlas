"""Lock docs/locks/LOCKED_DIAL_LIMITS_3.md: fixed points for the three dial limits made live in atlas@locked-2026-12-15a."""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "site/engine/parity"))
from eval_ref import OURS, evaluate  # noqa: E402

NEW = ("l.s05.weak-scale-nuclei", "l.s08.theta-hoyle", "l.s07.q-cooling")


def test_ours_passes_every_new_link():
    ev = evaluate({})
    for link in NEW:
        assert ev["links"][link] == "PASS"
    assert OURS["weak_scale"] == 1 and OURS["strong_cp_angle"] == 0 and OURS["fluctuation_amplitude"] == 1


def test_weak_scale_cut():
    assert evaluate({"weak_scale": 4.99})["links"]["l.s05.weak-scale-nuclei"] == "PASS"
    ev = evaluate({"weak_scale": 6})
    assert ev["stages"]["s05.hydrogen-table"] == "FAIL"
    assert ev["stages"]["s06.chemistry"] == "BLOCKED"
    assert ev["stages"]["s08.fusion-hoyle"] == "PASS"


def test_theta_cut():
    assert evaluate({"strong_cp_angle": 0.189})["links"]["l.s08.theta-hoyle"] == "PASS"
    ev = evaluate({"strong_cp_angle": 0.3})
    assert ev["stages"]["s08.fusion-hoyle"] == "FAIL"
    assert ev["stages"]["s11.life"] == "BLOCKED"
    assert ev["stages"]["s05.hydrogen-table"] == "PASS"


def test_ripple_cut():
    assert evaluate({"fluctuation_amplitude": 0.051})["links"]["l.s07.q-cooling"] == "PASS"
    ev = evaluate({"fluctuation_amplitude": 0.05})
    assert ev["stages"]["s07.stars"] == "FAIL"
    assert ev["stages"]["s09.planets"] == "BLOCKED"
    assert ev["stages"]["s07g.galaxies"] == "PASS"


def test_engine_links_match_yaml():
    import yaml

    root = Path(__file__).resolve().parents[2]
    ids = {yaml.safe_load(p.read_text())["id"] for p in (root / "atlas/links").glob("*.yaml")}
    assert set(evaluate({})["links"]) == ids
