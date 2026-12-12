"""Tests for verify.forge_ledger (Causal Kernel v1: experiment ledgers)."""
from pathlib import Path
import subprocess
import yaml
import pytest
from verify import forge_ledger as fl


def _init(tmp: Path) -> None:
    subprocess.run(["git", "init", "-q"], cwd=tmp, check=True)
    subprocess.run(["git", "config", "user.email", "t@t"], cwd=tmp, check=True)
    subprocess.run(["git", "config", "user.name", "t"], cwd=tmp, check=True)


def _commit(tmp: Path, msg: str) -> None:
    subprocess.run(["git", "add", "-A"], cwd=tmp, check=True)
    subprocess.run(["git", "commit", "-qm", msg], cwd=tmp, check=True)


def _exp(tmp: Path, preds, data="real", lock_first=True, results_text="A1 B1"):
    d = tmp / "docs" / "forge" / "x-v1"
    d.mkdir(parents=True)
    (d / "LEDGER.yaml").write_text(yaml.safe_dump(dict(experiment="x-v1", data=data, predictions=preds)))
    if lock_first:
        (d / "LOCK.md").write_text("lock")
        _commit(tmp, "lock")
        (d / "RESULTS.md").write_text(results_text)
        _commit(tmp, "results")
    else:
        (d / "LOCK.md").write_text("lock")
        (d / "RESULTS.md").write_text(results_text)
        _commit(tmp, "both at once")
    return d / "LEDGER.yaml"


def P(pid, value, op, thr, verdict, kind="open", blind=True):
    return dict(id=pid, says="s", kind=kind, blind=blind, value=value, rule=dict(op=op, threshold=thr), verdict=verdict)


def test_evaluate_ops():
    assert fl.evaluate(1, {"op": "<", "threshold": 2})
    assert fl.evaluate(-0.1, {"op": "abs<", "threshold": 0.2})
    assert fl.evaluate(["a", "b"], {"op": "set==", "threshold": ["b", "a"]})
    assert fl.evaluate(True, {"op": "is", "threshold": True})
    assert not fl.evaluate(0.3, {"op": ">=", "threshold": 0.7})


def test_clean_ledger_grades_real_open(tmp_path):
    _init(tmp_path)
    path = _exp(tmp_path, [P("A1", 0.4, ">", 0.3, "SURVIVED"), P("B1", 0.1, ">", 0.3, "KILLED")])
    s, errors = fl.check_ledger(tmp_path, path)
    assert errors == []
    assert s["grade"] == "real-open" and s["SURVIVED"] == 1 and s["KILLED"] == 1


def test_declared_verdict_must_match_rule(tmp_path):
    _init(tmp_path)
    path = _exp(tmp_path, [P("A1", 0.1, ">", 0.3, "SURVIVED")])
    _, errors = fl.check_ledger(tmp_path, path)
    assert any("L2" in e for e in errors)


def test_lock_must_precede_results(tmp_path):
    _init(tmp_path)
    path = _exp(tmp_path, [P("A1", 0.4, ">", 0.3, "SURVIVED")], lock_first=False)
    _, errors = fl.check_ledger(tmp_path, path)
    assert any("L1" in e for e in errors)


def test_known_answer_and_non_blind_do_not_raise_grade(tmp_path):
    _init(tmp_path)
    path = _exp(tmp_path, [P("A1", True, "is", True, "SURVIVED", kind="known-answer"),
                           P("B1", True, "is", True, "SURVIVED", blind=False)])
    s, errors = fl.check_ledger(tmp_path, path)
    assert errors == [] and s["grade"] == "real-calibration"


def test_simulation_is_model_only_and_cap_is_conjecture(tmp_path):
    _init(tmp_path)
    _exp(tmp_path, [P("A1", 1, ">=", 1, "SURVIVED")], data="simulation")
    summaries, errors = fl.run(tmp_path)
    assert errors == [] and summaries[0]["grade"] == "model-only" and summaries[0]["label_cap"] == "CONJECTURE"


def test_ids_must_appear_in_results(tmp_path):
    _init(tmp_path)
    path = _exp(tmp_path, [P("Z9", 0.4, ">", 0.3, "SURVIVED")], results_text="nothing here")
    _, errors = fl.check_ledger(tmp_path, path)
    assert any("L3" in e for e in errors)


def test_repository_ledgers_are_clean():
    summaries, errors = fl.run(fl.repo_root())
    assert errors == []
    assert all(s["label_cap"] == "CONJECTURE" for s in summaries)
