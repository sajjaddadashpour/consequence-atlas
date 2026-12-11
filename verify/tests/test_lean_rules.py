"""The Lean rule set (lean/) must agree with verify.weakest_link on the real repository.

Runs only where the Lean checker is built (`cd lean && lake build`); the Lean workflow in CI builds
it first. Set ATLAS_CHECK to the binary to use another build.
"""

from __future__ import annotations

import json
import os
import shutil
import subprocess
from pathlib import Path

import pytest

from verify.export_lean_input import export
from verify.validate import repo_root
from verify.weakest_link import analyse

ROOT = repo_root()
BIN = Path(os.environ.get("ATLAS_CHECK", ROOT / "lean" / ".lake" / "build" / "bin" / "atlas-check"))

pytestmark = pytest.mark.skipif(not BIN.exists(), reason="Lean checker not built (cd lean && lake build)")


def _lean(records: list[dict], tmp_path: Path) -> dict:
    inp = tmp_path / "records.json"
    inp.write_text(json.dumps(records), encoding="utf-8")
    run = subprocess.run([str(BIN), str(inp)], capture_output=True, text=True, check=True)
    return json.loads(run.stdout)


@pytest.fixture(scope="module")
def both(tmp_path_factory):
    tmp = tmp_path_factory.mktemp("lean")
    return analyse(ROOT), _lean(export(ROOT), tmp)


def test_flags_agree(both):
    py, lean = both
    assert lean["flags"] == py["flags"]
    assert lean["proved_flags_match_report"] is True


def test_dead_dependencies_agree(both):
    py, lean = both
    assert lean["dead_dependencies"] == py["dead_dependencies"]


@pytest.mark.parametrize("key", ["hub_refs_skipped", "cross_axis_refs", "cross_axis_capped", "typed_cards"])
def test_counters_agree(both, key):
    py, lean = both
    assert lean[key] == py[key]


def test_question_status_agrees(both):
    py, lean = both
    want = {q["id"]: (q["status"], q["answers"]) for q in py["questions"]}
    got = {q["id"]: (q["status"], q["answers"]) for q in lean["questions"]}
    assert got == want


def test_typed_graph_has_level_certificate(both):
    _, lean = both
    assert lean["typed_cycle_free"] is True


def _rec(i, kind="crosslink", label="CONJECTURE", **kw):
    r = {"id": i, "kind": kind, "path": f"atlas/crosslinks/{i}.yaml", "label": label, "refs": [],
         "rivals": [], "illustrates": [], "rival_role": None, "rival_set": None, "addresses": None}
    r.update(kw)
    return r


def test_synthetic_cases(tmp_path):
    recs = [
        _rec("x.strong", label="ESTABLISHED", depends_on=["x.weak", "c.fail", "l.der"]),
        _rec("x.weak", label="CONJECTURE"),
        _rec("c.fail", kind="card", label="FAILED", path="cards/c.json"),
        _rec("l.der", kind="link", label="DERIVED", path="atlas/links/l.yaml"),
        _rec("x.legacy", label="MAINSTREAM-HYPOTHESIS", refs=["l.dua", "x.rival"], rivals=["x.rival"]),
        _rec("x.rival", label="ANALOGY-ONLY"),
        _rec("l.dua", kind="link", label="DERIVED-UNDER-ASSUMPTION", path="atlas/links/d.yaml"),
        _rec("x.hub", label="CONJECTURE", rival_role="question", refs=["x.weak", "x.rival"]),
        _rec("x.cyc1", label="CONJECTURE", depends_on=["x.cyc2"]),
        _rec("x.cyc2", label="CONJECTURE", depends_on=["x.cyc1"]),
    ]
    out = _lean(recs, tmp_path)
    assert [(f["card"], f["depends_on"]) for f in out["flags"]] == [("x.strong", "x.weak"), ("x.legacy", "l.dua")]
    assert [f["depends_on"] for f in out["dead_dependencies"]] == ["c.fail"]
    assert out["cross_axis_refs"] == 1 and out["cross_axis_capped"] == 1 and out["hub_refs_skipped"] == 2
    assert out["typed_cycle_free"] is False


def test_no_sorry_or_axiom_in_rules():
    """The rule set proves everything it states: no `sorry`, no `native_decide`, no new `axiom`."""
    for f in (ROOT / "lean").rglob("*.lean"):
        if ".lake" in f.parts:
            continue
        text = f.read_text(encoding="utf-8")
        assert "sorry" not in text, f
        assert "native_decide" not in text, f
        assert "\naxiom " not in text, f


STANDARD_AXIOMS = {"propext", "Classical.choice", "Quot.sound"}


@pytest.mark.skipif(shutil.which("lake") is None, reason="lake not on PATH")
def test_headline_theorems_use_only_standard_axioms():
    run = subprocess.run(["lake", "env", "lean", "Audit.lean"], cwd=ROOT / "lean",
                         capture_output=True, text=True, check=True)
    lines = [ln for ln in run.stdout.splitlines() if ln.strip()]
    audit = (ROOT / "lean" / "Audit.lean").read_text(encoding="utf-8")
    assert len(lines) == audit.count("#print axioms"), run.stdout
    for ln in lines:
        if "does not depend on any axioms" in ln:
            continue
        used = set(ln.split("[", 1)[1].rstrip("]").replace(" ", "").split(","))
        assert used <= STANDARD_AXIOMS, ln
