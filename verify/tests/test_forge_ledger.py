"""Tests for verify.forge_ledger (Causal Kernel v1: experiment ledgers), round 2 of Board item 0081."""
import hashlib
import json
import subprocess
from pathlib import Path

import pytest
import yaml

from verify import forge_ledger as fl

LOCK = """# LOCK
A1 the effect is above 0.3.
B1 the other effect is above 0.3.
"""


def _git(tmp: Path, *args: str) -> str:
    return subprocess.run(["git", *args], cwd=tmp, check=True, capture_output=True, text=True).stdout.strip()


def _init(tmp: Path) -> None:
    _git(tmp, "init", "-q")
    _git(tmp, "config", "user.email", "t@t")
    _git(tmp, "config", "user.name", "t")


def _commit(tmp: Path, msg: str) -> str:
    _git(tmp, "add", "-A")
    _git(tmp, "commit", "-qm", msg)
    return _git(tmp, "rev-parse", "HEAD")


def _exp(tmp: Path, preds, data="real", lock=LOCK, results="A1 B1", lock_first=True, extra=None, addendum=None,
         name="x-v1"):
    """Build docs/forge/<name>: LOCK.md committed (then an optional addendum), RESULTS.md committed after,
    and a LEDGER.yaml bound to the last lock commit."""
    d = tmp / "docs" / "forge" / name
    d.mkdir(parents=True, exist_ok=True)
    (d / "LOCK.md").write_text(lock)
    if not lock_first:
        (d / "RESULTS.md").write_text(results)
    lk = _commit(tmp, "lock")
    if addendum:
        (d / "LOCK.md").write_text(lock + addendum)
        lk = _commit(tmp, "lock addendum")
    if lock_first:
        (d / "RESULTS.md").write_text(results)
        _commit(tmp, "results")
    blob = (d / "LOCK.md").read_bytes()
    doc = dict(experiment=name, data=data, lock_commit=lk, lock_sha256=hashlib.sha256(blob).hexdigest(),
               predictions=preds)
    doc.update(extra or {})
    (d / "LEDGER.yaml").write_text(yaml.safe_dump(doc, sort_keys=False))
    _commit(tmp, "ledger")
    return d / "LEDGER.yaml"


def P(pid, value, op, thr, verdict, kind="open", blind=True, **kw):
    p = dict(id=pid, says="s", kind=kind, blind=blind, value=value, rule=dict(op=op, threshold=thr), verdict=verdict)
    p.update(kw)
    return p


def _edit_ledger(path: Path, fn) -> None:
    doc = yaml.safe_load(path.read_text())
    fn(doc)
    path.write_text(yaml.safe_dump(doc, sort_keys=False))


# ---- evaluate ---------------------------------------------------------------------------------------

def test_evaluate_ops():
    assert fl.evaluate(1, {"op": "<", "threshold": 2})
    assert fl.evaluate(-0.1, {"op": "abs<", "threshold": 0.2})
    assert fl.evaluate(["a", "b"], {"op": "set==", "threshold": ["b", "a"]})
    assert fl.evaluate(True, {"op": "is", "threshold": True})
    assert fl.evaluate("feedforward", {"op": "==", "threshold": "feedforward"})
    assert not fl.evaluate(0.3, {"op": ">=", "threshold": 0.7})


@pytest.mark.parametrize("value,rule", [
    ("False", {"op": "is", "threshold": True}),       # a string is not a boolean
    (True, {"op": "<", "threshold": 5}),               # a boolean is not a number
    (float("nan"), {"op": "<", "threshold": 1}),       # NaN cannot be compared
    ("crashed", {"op": "==", "threshold": 1}),
])
def test_evaluate_is_type_strict(value, rule):
    with pytest.raises((TypeError, ValueError)):
        fl.evaluate(value, rule)


# ---- L1 / L1b -----------------------------------------------------------------------------------------

def test_clean_ledger_without_a_locked_primary_is_exploratory(tmp_path):
    _init(tmp_path)
    path = _exp(tmp_path, [P("A1", 0.4, ">", 0.3, "SURVIVED"), P("B1", 0.1, ">", 0.3, "KILLED")])
    s, errors = fl.check_ledger(tmp_path, path)
    assert errors == []
    assert s["grade"] == "real-exploratory" and s["SURVIVED"] == 1 and s["KILLED"] == 1


def test_locked_primary_that_survives_is_real_open(tmp_path):
    _init(tmp_path)
    lock = "# LOCK\nA1 (primary) the effect is above 0.3.\nB1 the other effect is above 0.3.\n"
    path = _exp(tmp_path, [P("A1", 0.4, ">", 0.3, "SURVIVED"), P("B1", 0.1, ">", 0.3, "KILLED")], lock=lock,
                extra={"primary": "A1"})
    s, errors = fl.check_ledger(tmp_path, path)
    assert errors == [] and s["grade"] == "real-open"


def test_primary_must_be_called_primary_in_the_lock(tmp_path):
    _init(tmp_path)
    path = _exp(tmp_path, [P("A1", 0.4, ">", 0.3, "SURVIVED"), P("B1", 0.1, ">", 0.3, "KILLED")],
                extra={"primary": "A1"})
    _, errors = fl.check_ledger(tmp_path, path)
    assert any("primary is not called primary" in e for e in errors)


def test_declared_verdict_must_match_rule(tmp_path):
    _init(tmp_path)
    path = _exp(tmp_path, [P("A1", 0.1, ">", 0.3, "SURVIVED"), P("B1", 0.1, ">", 0.3, "KILLED")])
    _, errors = fl.check_ledger(tmp_path, path)
    assert any("L2" in e for e in errors)


def test_lock_must_precede_results(tmp_path):
    _init(tmp_path)
    path = _exp(tmp_path, [P("A1", 0.4, ">", 0.3, "SURVIVED"), P("B1", 0.1, ">", 0.3, "KILLED")], lock_first=False)
    _, errors = fl.check_ledger(tmp_path, path)
    assert any("not a strict ancestor" in e for e in errors)


def test_retuned_threshold_is_caught(tmp_path):
    """Mutation M1: the ledger's threshold no longer matches the locked one."""
    _init(tmp_path)
    path = _exp(tmp_path, [P("A1", 0.25, ">", 0.2, "SURVIVED"), P("B1", 0.1, ">", 0.3, "KILLED")])
    _, errors = fl.check_ledger(tmp_path, path)
    assert any("L1b threshold 0.2" in e for e in errors)


def test_deleted_prediction_is_caught(tmp_path):
    """Mutation M2: a locked prediction (here a killed one) is missing from the ledger."""
    _init(tmp_path)
    path = _exp(tmp_path, [P("A1", 0.4, ">", 0.3, "SURVIVED")])
    _, errors = fl.check_ledger(tmp_path, path)
    assert any("lock names B1" in e for e in errors)


def test_report_only_and_not_ids_cover_lock_tokens(tmp_path):
    _init(tmp_path)
    lock = LOCK + "C4 (report only) a median.\nGenes: TP53.\n"
    path = _exp(tmp_path, [P("A1", 0.4, ">", 0.3, "SURVIVED"), P("B1", 0.1, ">", 0.3, "KILLED")], lock=lock,
                extra={"report_only": {"C4": "report only"}, "not_ids": ["TP53"]})
    _, errors = fl.check_ledger(tmp_path, path)
    assert errors == []


def test_duplicate_ids_are_caught(tmp_path):
    """Mutation M4."""
    _init(tmp_path)
    path = _exp(tmp_path, [P("A1", 0.4, ">", 0.3, "SURVIVED"), P("A1", 0.4, ">", 0.3, "SURVIVED"),
                           P("B1", 0.1, ">", 0.3, "KILLED")])
    _, errors = fl.check_ledger(tmp_path, path)
    assert any("used more than once" in e for e in errors)


def test_lock_edited_after_results_is_caught(tmp_path):
    """Mutation M12."""
    _init(tmp_path)
    path = _exp(tmp_path, [P("A1", 0.4, ">", 0.3, "SURVIVED"), P("B1", 0.1, ">", 0.3, "KILLED")])
    (path.parent / "LOCK.md").write_text(LOCK.replace("0.3.\nB1", "0.2.\nB1"))
    _commit(tmp_path, "edit lock after results")
    _, errors = fl.check_ledger(tmp_path, path)
    assert any("edited after lock_commit" in e for e in errors)


def test_lock_sha256_must_match(tmp_path):
    _init(tmp_path)
    path = _exp(tmp_path, [P("A1", 0.4, ">", 0.3, "SURVIVED"), P("B1", 0.1, ">", 0.3, "KILLED")])
    _edit_ledger(path, lambda d: d.update(lock_sha256="0" * 64))
    _, errors = fl.check_ledger(tmp_path, path)
    assert any("lock_sha256" in e for e in errors)


def test_addendum_prediction_never_raises_a_grade(tmp_path):
    _init(tmp_path)
    path = _exp(tmp_path, [P("A1", 0.1, ">", 0.3, "KILLED"), P("B1", 0.1, ">", 0.3, "KILLED"),
                           P("C1", 0.4, ">", 0.3, "SURVIVED")],
                addendum="C1 added before results: above 0.3.\n", results="A1 B1 C1")
    s, errors = fl.check_ledger(tmp_path, path)
    assert errors == [] and s["addenda"] == ["C1"] and s["grade"] == "real-informed"


def test_shallow_clone_is_reported_not_passed(tmp_path):
    src = tmp_path / "src"
    src.mkdir()
    _init(src)
    _exp(src, [P("A1", 0.4, ">", 0.3, "SURVIVED"), P("B1", 0.1, ">", 0.3, "KILLED")])
    shallow = tmp_path / "shallow"
    subprocess.run(["git", "clone", "-q", "--depth", "1", f"file://{src}", str(shallow)], check=True)
    summaries, errors = fl.run(shallow)
    assert any(e.startswith("L1 not evaluated") for e in errors)
    assert summaries[0]["l1"] == "not evaluated"


# ---- L2 / L3 ------------------------------------------------------------------------------------------

def test_invalid_and_uninformative_need_a_note_and_do_not_count(tmp_path):
    _init(tmp_path)
    path = _exp(tmp_path, [dict(id="A1", says="s", kind="open", blind=True, verdict="INVALID", note="run crashed"),
                           dict(id="B1", says="s", kind="open", blind=True, verdict="UNINFORMATIVE")])
    s, errors = fl.check_ledger(tmp_path, path)
    assert any("UNINFORMATIVE needs a note" in e for e in errors)
    assert s["graded"] == 0 and s["grade"] == "not-tested"


def test_null_prediction_needs_a_ci_inside_the_band(tmp_path):
    _init(tmp_path)
    lock = "# LOCK\nA1 no correlation: |rho| < 0.2.\nB1 the other effect is above 0.3.\n"
    preds = [P("A1", -0.09, "abs<", 0.2, "SURVIVED", ci=[-0.32, 0.14]), P("B1", 0.1, ">", 0.3, "KILLED")]
    path = _exp(tmp_path, preds, lock=lock)
    _, errors = fl.check_ledger(tmp_path, path)
    assert any("null prediction not shown" in e for e in errors)
    _edit_ledger(path, lambda d: d["predictions"][0].update(ci=[-0.15, 0.1]))
    _, errors = fl.check_ledger(tmp_path, path)
    assert errors == []


def test_ids_must_appear_in_results_as_whole_tokens(tmp_path):
    _init(tmp_path)
    path = _exp(tmp_path, [P("A1", 0.4, ">", 0.3, "SURVIVED"), P("B1", 0.1, ">", 0.3, "KILLED")], results="A10 B1")
    _, errors = fl.check_ledger(tmp_path, path)
    assert any("A1: L3" in e for e in errors)


def test_value_from_json_and_csv(tmp_path):
    _init(tmp_path)
    d = tmp_path / "docs" / "forge" / "x-v1"
    d.mkdir(parents=True)
    (d / "out.json").write_text(json.dumps({"a": {"b": [0.1, 0.4]}}))
    (d / "out.csv").write_text("g,v\nx,0.1\ny,0.05\ny,0.15\n")
    assert fl.read_value(d, {"file": "out.json", "path": "a.b.1"}) == 0.4
    assert fl.read_value(d, {"file": "out.csv", "column": "v", "where": {"g": "y"}, "agg": "median"}) == pytest.approx(0.1)
    preds = [dict(id="A1", says="s", kind="open", blind=True, value=0.5, rule=dict(op=">", threshold=0.3),
                  verdict="SURVIVED", value_from={"file": "out.json", "path": "a.b.1"}),
             P("B1", 0.1, ">", 0.3, "KILLED")]
    path = _exp(tmp_path, preds)
    _, errors = fl.check_ledger(tmp_path, path)
    assert any("differs from file value" in e for e in errors)


# ---- L4 ------------------------------------------------------------------------------------------------

def test_known_answer_and_non_blind_do_not_raise_grade(tmp_path):
    _init(tmp_path)
    path = _exp(tmp_path, [P("A1", True, "is", True, "SURVIVED", kind="known-answer"),
                           P("B1", True, "is", True, "SURVIVED", blind=False)])
    s, errors = fl.check_ledger(tmp_path, path)
    assert errors == [] and s["grade"] == "real-calibration"


def test_non_blind_known_answer_is_not_calibration(tmp_path):
    """Mutation M7: a non-blind known-answer survival must not raise null to real-calibration."""
    _init(tmp_path)
    path = _exp(tmp_path, [P("A1", True, "is", True, "SURVIVED", kind="known-answer", blind=False),
                           P("B1", False, "is", True, "KILLED")])
    s, errors = fl.check_ledger(tmp_path, path)
    assert errors == [] and s["grade"] == "real-informed" and s["known_survived"] == 0


def test_derived_never_raises(tmp_path):
    _init(tmp_path)
    path = _exp(tmp_path, [P("A1", True, "is", True, "SURVIVED", kind="derived"), P("B1", True, "is", True, "SURVIVED", kind="derived")])
    s, errors = fl.check_ledger(tmp_path, path)
    assert errors == [] and s["grade"] == "model-only"


def test_simulation_is_model_only_and_cap_is_conjecture(tmp_path):
    _init(tmp_path)
    _exp(tmp_path, [P("A1", 1, ">=", 0.3, "SURVIVED"), P("B1", 1, ">=", 0.3, "SURVIVED")], data="simulation")
    summaries, errors = fl.run(tmp_path)
    assert errors == [] and summaries[0]["grade"] == "model-only" and summaries[0]["label_cap"] == "CONJECTURE"


def test_mixed_experiment_states_data_per_prediction(tmp_path):
    _init(tmp_path)
    path = _exp(tmp_path, [P("A1", 0.4, ">", 0.3, "SURVIVED", data="real"), P("B1", 0.4, ">", 0.3, "SURVIVED")], data="mixed")
    s, errors = fl.check_ledger(tmp_path, path)
    assert any("B1: data must be" in e for e in errors)
    _edit_ledger(path, lambda d: d["predictions"][1].update(data="simulation"))
    s, errors = fl.check_ledger(tmp_path, path)
    assert errors == [] and s["qualifying_ids"] == ["A1"]


def test_holm_over_the_locked_family(tmp_path):
    """country-membranes shape: one survivor with one-sided p 0.037 in a locked family of three fails Holm."""
    _init(tmp_path)
    lock = "# LOCK\nC1 inverted U (p < 0.05).\nC2 middle third highest.\nC3 war slows growth (p < 0.05).\n"
    preds = [P("C1", False, "is", True, "KILLED", p_value=0.518, sided="two"),
             P("C2", False, "is", True, "KILLED"),
             P("C3", 0.037, "<", 0.05, "SURVIVED", p_value=0.037, sided="one")]
    path = _exp(tmp_path, preds, lock=lock, results="C1 C2 C3")
    s, errors = fl.check_ledger(tmp_path, path)
    assert errors == [] and s["qualifying"] == 0 and s["grade"] == "real-informed"
    c3 = [h for h in s["holm"] if h[0].endswith("C3")][0]
    assert c3[2] == pytest.approx(0.111) and c3[3] is False
    _edit_ledger(path, lambda d: d["predictions"][2].update(value=0.0001, p_value=0.0001))
    s, errors = fl.check_ledger(tmp_path, path)
    assert errors == [] and s["grade"] == "real-exploratory"


def test_p_value_needs_sidedness(tmp_path):
    _init(tmp_path)
    path = _exp(tmp_path, [P("A1", 0.4, ">", 0.3, "SURVIVED", p_value=0.01), P("B1", 0.1, ">", 0.3, "KILLED")])
    _, errors = fl.check_ledger(tmp_path, path)
    assert any("sided" in e for e in errors)


def test_equivalent_predictions_count_once(tmp_path):
    _init(tmp_path)
    path = _exp(tmp_path, [P("A1", 0.4, ">", 0.3, "SURVIVED"), P("B1", 0.4, ">", 0.3, "SURVIVED", equivalent_to="A1")])
    s, errors = fl.check_ledger(tmp_path, path)
    assert errors == [] and s["graded"] == 1 and s["qualifying"] == 1


def test_review_flags_lower_but_never_raise(tmp_path):
    _init(tmp_path)
    flags = [dict(id="A1", by="philosopher", set={"kind": "known-answer"}, why="published before the lock")]
    path = _exp(tmp_path, [P("A1", 0.4, ">", 0.3, "SURVIVED"), P("B1", 0.1, ">", 0.3, "KILLED")],
                extra={"review_flags": flags})
    s, errors = fl.check_ledger(tmp_path, path)
    assert errors == [] and s["grade"] == "real-calibration"
    _edit_ledger(path, lambda d: d.update(review_flags=[dict(id="B1", by="x", set={"verdict": "SURVIVED"}, why="y")]))
    _, errors = fl.check_ledger(tmp_path, path)
    assert any("may only lower" in e for e in errors)


# ---- L5 / v1.3 -----------------------------------------------------------------------------------------

def test_replication_never_raises_the_cap(tmp_path):
    """Mutations M5/M5b: self- or mutual replication of real-open runs stays CONJECTURE."""
    _init(tmp_path)
    lock = "# LOCK\nA1 (primary) the effect is above 0.3.\nB1 the other effect is above 0.3.\n"
    preds = [P("A1", 0.4, ">", 0.3, "SURVIVED"), P("B1", 0.1, ">", 0.3, "KILLED")]
    _exp(tmp_path, preds, lock=lock, extra={"primary": "A1", "replicates": ["y-v1"]})
    # different RESULTS text: git --follow would read an identical file as a rename (strict, but spurious)
    _exp(tmp_path, preds, lock=lock, extra={"primary": "A1", "replicates": ["x-v1"]}, name="y-v1",
         results="replication: A1 B1")
    summaries, errors = fl.run(tmp_path)
    assert errors == [] and {s["grade"] for s in summaries} == {"real-open"}
    assert {s["label_cap"] for s in summaries} == {"CONJECTURE"}


def test_card_above_cap_is_warned(tmp_path):
    (tmp_path / "atlas").mkdir()
    (tmp_path / "atlas" / "c.yaml").write_text("label: MAINSTREAM-HYPOTHESIS\nnote: see docs/forge/x-v1\n")
    problems = fl.card_caps(tmp_path, {"x-v1": {"label_cap": "CONJECTURE"}})
    assert len(problems) == 1 and "exceeds the cap" in problems[0]


def test_repository_ledgers_are_clean():
    root = fl.repo_root()
    if fl.is_shallow(root):
        pytest.skip("L1 needs full git history; this is a shallow clone (verify.forge_ledger reports it as not evaluated)")
    summaries, errors = fl.run(root)
    assert errors == []
    assert all(s["label_cap"] == "CONJECTURE" for s in summaries)
