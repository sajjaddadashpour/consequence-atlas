"""Rules for atlas/attempts entries (test records, programs, hypotheses).

Rival sets are not an attempt feature: they live on crosslinks (rival_set / rival_role /
rivals / relation) and are checked by the crosslink rival-set rules. These tests cover
only the additive attempt checks.
"""

from __future__ import annotations

from pathlib import Path

from verify.validate import validate_root

BASE = """id: a.prog.demo
kind: program
title: Demo program
statement: A demo program.
field: physics
origin:
  type: outside-program
label: CONJECTURE
status: active
verdict: OPEN
changes_if: Something observable.
"""


def _write(tmp_path: Path, text: str) -> list[str]:
    folder = tmp_path / "atlas" / "attempts" / "programs"
    folder.mkdir(parents=True)
    (folder / "demo.yaml").write_text(text, encoding="utf-8")
    return [issue.message for issue in validate_root(tmp_path).issues]


def test_a_plain_program_is_valid(tmp_path: Path):
    assert _write(tmp_path, BASE) == []


def test_contested_needs_a_rival_set_crosslink(tmp_path: Path):
    issues = _write(tmp_path, BASE.replace("status: active", "status: contested"))
    assert any("no rival-set crosslink points to it" in m for m in issues)


def test_established_program_is_allowed_outside_sets(tmp_path: Path):
    assert _write(tmp_path, BASE.replace("CONJECTURE", "ESTABLISHED")) == []


def test_no_contested_label(tmp_path: Path):
    assert _write(tmp_path, BASE.replace("label: CONJECTURE", "label: CONTESTED"))


def test_attempts_carry_no_rivals_block(tmp_path: Path):
    text = BASE + "rivals:\n  question: q\n  relation: exclusive\n  members: [a.prog.x]\n  other_branch: other branch\n"
    assert _write(tmp_path, text)


def test_fringe_cannot_be_mainstream(tmp_path: Path):
    text = BASE.replace("CONJECTURE", "MAINSTREAM-HYPOTHESIS") + "fringe: true\n"
    assert _write(tmp_path, text)


def test_test_record_needs_lock_and_locked_verdict(tmp_path: Path):
    text = BASE.replace("kind: program", "kind: test-record").replace("verdict: OPEN", "verdict: KILLED")
    assert _write(tmp_path, text)


def test_open_is_not_a_test_verdict(tmp_path: Path):
    text = BASE.replace("kind: program", "kind: hypothesis")
    assert _write(tmp_path, text)


def _write_with_spine(tmp_path: Path, text: str) -> list[str]:
    (tmp_path / "dials").mkdir()
    (tmp_path / "dials" / "alpha.yaml").write_text(
        "id: alpha\nname: Fine-structure constant\nsymbol: a\nunits: dimensionless\nours: 0.0073\n"
        "range: [1.0e-06, 1.0]\nscale: log\nsources: []\n",
        encoding="utf-8",
    )
    return _write(tmp_path, text)


EXPLAINS = "explains:\n- target: {t}\n  how: Ties the coupling to one unified value.\n  basis: guess\n"


def test_explains_a_dial_is_valid(tmp_path: Path):
    issues = _write_with_spine(tmp_path, BASE + EXPLAINS.format(t="alpha"))
    assert not any("explains" in m for m in issues), issues


def test_explains_target_must_be_on_the_spine(tmp_path: Path):
    issues = _write_with_spine(tmp_path, BASE + EXPLAINS.format(t="a.prog.other"))
    assert any("not a stage, dial or atlas link id" in m for m in issues)


def test_explains_needs_a_basis(tmp_path: Path):
    text = BASE + "explains:\n- target: alpha\n  how: Ties the coupling to one unified value.\n"
    assert _write_with_spine(tmp_path, text)


# ---- lineage (family tree) ----------------------------------------------

def _prog(slug: str, extra: str = "", verdict: str = "OPEN") -> str:
    return BASE.replace("a.prog.demo", f"a.prog.{slug}").replace("verdict: OPEN", f"verdict: {verdict}") + extra


def _write_many(tmp_path: Path, files: dict[str, str]) -> list[str]:
    folder = tmp_path / "atlas" / "attempts" / "programs"
    folder.mkdir(parents=True)
    for slug, text in files.items():
        (folder / f"{slug}.yaml").write_text(text, encoding="utf-8")
    return [issue.message for issue in validate_root(tmp_path).issues]


def test_lineage_descends_from_an_existing_attempt_is_valid(tmp_path: Path):
    child = _prog("child", "lineage:\n- type: descends-from\n  to: a.prog.parent\n  basis: standard\n")
    assert _write_many(tmp_path, {"parent": _prog("parent"), "child": child}) == []


def test_lineage_target_must_exist(tmp_path: Path):
    child = _prog("child", "lineage:\n- type: descends-from\n  to: a.prog.nobody\n  basis: guess\n")
    assert any("no attempt with that id" in m for m in _write_many(tmp_path, {"child": child}))


def test_lineage_no_self_edge(tmp_path: Path):
    me = _prog("me", "lineage:\n- type: reduces-to\n  to: a.prog.me\n  basis: guess\n")
    assert any("cannot point at itself" in m for m in _write_many(tmp_path, {"me": me}))


def test_lineage_descends_from_cycle_is_rejected(tmp_path: Path):
    a = _prog("aaa", "lineage:\n- type: descends-from\n  to: a.prog.bbb\n  basis: guess\n")
    b = _prog("bbb", "lineage:\n- type: descends-from\n  to: a.prog.aaa\n  basis: guess\n")
    assert any("has a cycle" in m for m in _write_many(tmp_path, {"aaa": a, "bbb": b}))


def test_lineage_killed_by_needs_experiment_and_source(tmp_path: Path):
    dead = _prog("dead", "lineage:\n- type: killed-by\n  basis: standard\n", verdict="KILLED")
    issues = _write_many(tmp_path, {"dead": dead})
    assert any("needs `experiment`" in m for m in issues)
    assert any("needs `sources` or `external_refs`" in m for m in issues)


def test_lineage_killed_by_with_experiment_and_ref_is_valid(tmp_path: Path):
    dead = _prog(
        "dead",
        "lineage:\n- type: killed-by\n  experiment: A null result\n  external_refs: [arxiv:0000.00000]\n  basis: standard\n",
        verdict="KILLED",
    )
    assert _write_many(tmp_path, {"dead": dead}) == []


def test_lineage_killed_by_on_a_live_attempt_needs_part(tmp_path: Path):
    text = "lineage:\n- type: killed-by\n  experiment: A null result\n  external_refs: [arxiv:0000.00000]\n  basis: standard\n"
    issues = _write_many(tmp_path, {"live": _prog("live", text)})
    assert any("say which `part` was killed" in m for m in issues)


def test_lineage_cited_needs_a_real_source(tmp_path: Path):
    child = _prog("child", "lineage:\n- type: descends-from\n  to: a.prog.parent\n  basis: cited\n")
    issues = _write_many(tmp_path, {"parent": _prog("parent"), "child": child})
    assert any("basis=cited needs `sources`" in m for m in issues)
    child2 = child + "  sources: [no.such.source]\n"
    issues = _write_many(tmp_path / "x", {"parent": _prog("parent"), "child": child2})
    assert any("is not in sources/" in m for m in issues)


def test_lineage_shares_prediction_on_one_side_only(tmp_path: Path):
    edge = "lineage:\n- type: shares-prediction\n  to: a.prog.{o}\n  prediction: Same thing.\n  basis: guess\n"
    a = _prog("aaa", edge.format(o="bbb"))
    b = _prog("bbb", edge.format(o="aaa"))
    assert any("keep it on one side" in m for m in _write_many(tmp_path, {"aaa": a, "bbb": b}))


def test_lineage_prediction_only_on_shares_prediction(tmp_path: Path):
    child = _prog(
        "child", "lineage:\n- type: descends-from\n  to: a.prog.parent\n  prediction: x y z\n  basis: guess\n"
    )
    issues = _write_many(tmp_path, {"parent": _prog("parent"), "child": child})
    assert any("only for shares-prediction" in m for m in issues)
