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
