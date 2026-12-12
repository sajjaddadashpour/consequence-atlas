"""Questions layer: question files, typed crosslink links, weakest-link report and question status."""

from __future__ import annotations

import shutil
from pathlib import Path

import pytest

from verify import migrate_questions
from verify.validate import validate_root
from verify.weakest_link import analyse, question_status

REPO = Path(__file__).resolve().parents[2]
RIVAL_SET = Path(__file__).parent / "fixtures" / "good" / "rival-set"

GOOD_Q = (
    "id: q.lithium\n"
    "asks: what\n"
    "statement: Why do old stars show less lithium than predicted?\n"
    "fields: [physics, chemistry]\n"
    "relation: exclusive\n"
    "card: x.li-q\n"
    "other: x.li-other\n"
)


def _tree(tmp_path: Path, question: str | None = GOOD_Q) -> Path:
    root = tmp_path / "t"
    shutil.copytree(RIVAL_SET, root)
    if question is not None:
        (root / "atlas" / "questions").mkdir()
        (root / "atlas" / "questions" / "q.lithium.yaml").write_text(question, encoding="utf-8")
    return root


def _errors(root: Path) -> str:
    return "\n".join(str(i) for i in validate_root(root).issues)


def _warnings(root: Path) -> str:
    return "\n".join(str(i) for i in validate_root(root).warnings)


def _edit(root: Path, name: str, old: str, new: str) -> None:
    path = root / "atlas" / "crosslinks" / name
    path.write_text(path.read_text(encoding="utf-8").replace(old, new), encoding="utf-8")


def test_good_question_validates(tmp_path):
    assert _errors(_tree(tmp_path)) == ""


def test_missing_question_file_is_only_a_warning(tmp_path):
    root = _tree(tmp_path, question=None)
    assert _errors(root) == ""
    assert "1 rival sets have no question file yet" in _warnings(root)


@pytest.mark.parametrize(
    "change, expected",
    [
        (("card: x.li-q", "card: x.li-a"), "must be the rival_role=question crosslink"),
        (("other: x.li-other", "other: x.li-ghost"), "is not a crosslink"),
        (("relation: exclusive", "relation: combinable"), "differs from its rival set"),
        (("id: q.lithium", "id: q.beryllium"), "is not the rival_set of any crosslink"),
        (("asks: what", "asks: when"), "when"),
        (("card: x.li-q", "card: x.li-q\nlabel: CONJECTURE"), "label"),  # questions carry no label
    ],
)
def test_bad_question(tmp_path, change, expected):
    root = _tree(tmp_path, GOOD_Q.replace(*change))
    assert expected in _errors(root)


def test_typed_links_must_resolve_and_agree(tmp_path):
    root = _tree(tmp_path)
    _edit(root, "physics__chemistry__li-a.yaml", "rival_role: rival", "rival_role: rival\ndepends_on: [x.nowhere]")
    assert "'x.nowhere', which does not resolve" in _errors(root)

    root = _tree(tmp_path / "2")
    _edit(root, "physics__chemistry__li-a.yaml", "rival_role: rival", "rival_role: rival\naddresses: q.other-question")
    text = _errors(root)
    assert "has no file in atlas/questions/" in text and "differs from rival_set" in text

    root = _tree(tmp_path / "3")
    _edit(
        root,
        "physics__chemistry__li-a.yaml",
        "rival_role: rival",
        "rival_role: rival\ndepends_on: [x.li-q]\nillustrates:\n- {ref: x.li-q, breaks_if: \"The example turns out unrelated.\"}",
    )
    assert "both depends_on and illustrates" in _errors(root)

    root = _tree(tmp_path / "4")
    _edit(root, "physics__chemistry__li-a.yaml", "rival_role: rival", "rival_role: rival\nillustrates:\n- {ref: x.li-q}")
    assert "breaks_if" in _errors(root)


def test_typed_depends_on_is_compared(tmp_path):
    root = _tree(tmp_path)
    _edit(root, "physics__chemistry__li-other.yaml", "label: CONJECTURE", "label: ANALOGY-ONLY")
    _edit(root, "physics__chemistry__li-a.yaml", "rival_role: rival", "rival_role: rival\ndepends_on: [x.li-other]")
    flags = analyse(root)["flags"]
    assert [(f["card"], f["depends_on"], f["typed"]) for f in flags] == [("x.li-a", "x.li-other", True)]


def test_question_status():
    est = {"label": "ESTABLISHED"}
    mh = {"label": "MAINSTREAM-HYPOTHESIS"}
    cj = {"label": "CONJECTURE"}
    assert question_status([cj, cj]) == "open"
    assert question_status([mh, cj]) == "open"
    assert question_status([mh, mh]) == "contested"
    assert question_status([est, cj]) == "answered"
    assert question_status([est, mh]) == "contested"


def test_repository_hub_alarms_clear_and_real_catches_remain():
    """Issue #76: 26 hub alarms were false; the non-hub catches must still be reported."""
    result = analyse(REPO)
    assert result["hub_refs_skipped"] > 0
    flagged = {f["card"] for f in result["flags"]}
    assert not any(card.endswith("-question") for card in flagged)
    assert {
        "x.philosophy.independent-witnesses",
        "x.philosophy.duhem-auxiliary-holism",
        "x.philosophy.multiple-working-hypotheses",
        "x.physics.de-rival-constant-lambda",
    } <= flagged


def test_migration_files_are_present_and_match():
    assert migrate_questions.main(["--check"]) == 0
    assert len(list((REPO / "atlas" / "questions").glob("*.yaml"))) >= 20


def test_shares_mechanism_and_strains_rules(tmp_path):
    root = _tree(tmp_path)
    _edit(root, "physics__chemistry__li-a.yaml", "rival_role: rival",
          "rival_role: rival\nshares_mechanism:\n- {ref: x.nowhere, mechanism: \"One mechanism for both.\", breaks_if: \"They turn out unrelated.\"}")
    assert "is not a crosslink" in _errors(root)

    root = _tree(tmp_path / "2")
    _edit(root, "physics__chemistry__li-a.yaml", "rival_role: rival",
          "rival_role: rival\nstrains:\n- {question: q.lithium, effect: harder, size: \"+1 sigma\", breaks_if: \"A joint fit shows no cost.\"}")
    assert "strains its own question" in _errors(root)

    root = _tree(tmp_path / "3")
    _edit(root, "physics__chemistry__li-a.yaml", "rival_role: rival",
          "rival_role: rival\nstrains:\n- {question: q.elsewhere, effect: easier, size: \"-1 sigma\", breaks_if: \"A joint fit shows no gain.\"}")
    assert "has no file in atlas/questions/" in _errors(root)

    root = _tree(tmp_path / "4")
    _edit(root, "physics__chemistry__li-a.yaml", "rival_role: rival",
          "rival_role: rival\nshares_mechanism:\n- {ref: x.li-a, mechanism: \"One mechanism for both.\", breaks_if: \"They turn out unrelated.\"}")
    assert "shares a mechanism with itself" in _errors(root)

    root = _tree(tmp_path / "5")
    _edit(root, "physics__chemistry__li-a.yaml", "rival_role: rival",
          "rival_role: rival\nshares_mechanism:\n- {ref: x.li-other, mechanism: \"One mechanism for both.\", breaks_if: \"They turn out unrelated.\"}"
          "\n- {ref: x.li-other, mechanism: \"One mechanism for both.\", breaks_if: \"They turn out unrelated.\"}")
    assert "does not list it back" in _warnings(root)
    assert "more than once in shares_mechanism" in _warnings(root)
    assert not _errors(root)


def test_strains_effect_may_be_mixed_but_not_anything(tmp_path):
    for i, (effect, schema_error) in enumerate((("mixed", False), ("sideways", True))):
        root = _tree(tmp_path / str(i))
        _edit(root, "physics__chemistry__li-a.yaml", "rival_role: rival",
              f"rival_role: rival\nstrains:\n- {{question: q.elsewhere, effect: {effect}, size: \"+1 or -1 sigma\", breaks_if: \"A joint fit shows no cost.\"}}")
        errors = _errors(root)
        assert "has no file in atlas/questions/" in errors
        assert ("sideways" in errors) == schema_error


def test_unifier_clusters_and_strains_are_reported(tmp_path):
    root = _tree(tmp_path)
    _edit(root, "physics__chemistry__li-a.yaml", "rival_role: rival",
          "rival_role: rival\nshares_mechanism:\n- {ref: x.li-other, mechanism: \"One mechanism for both.\", breaks_if: \"They turn out unrelated.\"}")
    result = analyse(root)
    assert result["clusters"] == [{"answers": ["x.li-a", "x.li-other"], "questions": ["q.lithium"]}]


def test_repository_has_cross_question_unifiers():
    result = analyse(REPO)
    multi = [c for c in result["clusters"] if len(c["questions"]) > 1]
    assert {"q.physics.dark-matter-composition", "q.physics.strong-cp"} in [set(c["questions"]) for c in multi]
    assert any(s["question"] == "q.physics.hubble-tension" for s in result["strains"])
