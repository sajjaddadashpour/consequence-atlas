"""A link's `lean:` list: DERIVED links name the Lean theorems that check their arithmetic.

verify/validate.py checks the names against lean/AtlasRules and the inputs against the link's
sources. That Lean accepts each named theorem on standard axioms only is checked in
test_lean_rules.py (the Lean workflow)."""

from __future__ import annotations

import shutil
from pathlib import Path

import pytest

from verify.lean_index import declared_theorems
from verify.validate import repo_root, validate_root

MINI = Path(__file__).parent / "fixtures" / "good" / "mini"
LINK = """id: l.bound
from: s.from-node
to: s.to-node
label: {label}
condition: "dial_fixture > 0"
assumptions:
  - "fixture assumption"
sources:
  - src.fixture
lean:
  - theorem: {theorem}
    statement: {statement}
    layer: core
    shows: "what it states"
    inputs: [{inputs}]
"""


def _issues(tmp_path: Path, **kw) -> str:
    root = tmp_path / "t"
    shutil.copytree(MINI, root)
    fields = {"label": "DERIVED-UNDER-ASSUMPTION", "theorem": "Atlas.Derivations.D1.n3_stable",
              "statement": "Atlas.Statements.D1.n3_stable", "inputs": "src.fixture", **kw}
    (root / "atlas" / "links" / "l.bound.yaml").write_text(LINK.format(**fields), encoding="utf-8")
    return "\n".join(str(i) for i in validate_root(root).issues)


def test_a_declared_theorem_with_cited_inputs_is_valid(tmp_path):
    assert _issues(tmp_path) == ""


def test_an_undeclared_theorem_is_an_error(tmp_path):
    out = _issues(tmp_path, theorem="Atlas.Derivations.D1.no_such_theorem")
    assert "names Lean theorem 'Atlas.Derivations.D1.no_such_theorem', which is not declared" in out


def test_inputs_must_be_among_the_links_sources(tmp_path):
    out = _issues(tmp_path, inputs="src.fixture, derive.d1")
    assert "lists inputs that are not among the link's sources: 'derive.d1'" in out


def test_only_derived_links_may_name_theorems(tmp_path):
    out = _issues(tmp_path, label="IMPORTED")
    assert "names Lean theorems but is labelled 'IMPORTED'" in out


def test_binding_shape_is_checked_by_the_schema(tmp_path):
    root = tmp_path / "t"
    shutil.copytree(MINI, root)
    bad = LINK.format(label="DERIVED", theorem="n3_stable", statement="Atlas.Statements.D1.n3_stable", inputs="src.fixture").replace('    shows: "what it states"\n', "")
    (root / "atlas" / "links" / "l.bound.yaml").write_text(bad, encoding="utf-8")
    out = "\n".join(str(i) for i in validate_root(root).issues)
    assert "l.bound.yaml" in out and ("shows" in out or "pattern" in out or "does not match" in out)


def test_declared_theorems_reads_namespaces():
    names = declared_theorems(repo_root())
    assert "Atlas.Derivations.D1.n3_stable" in names
    assert "Atlas.Derivations.D10.dial_189" in names
    assert "Atlas.Strength.le_trans" in names


def test_every_binding_in_the_repository_names_a_declared_theorem():
    declared = declared_theorems(repo_root())
    bound = [(d.document["id"], e["theorem"]) for d in validate_root(repo_root()).documents
             if d.kind == "link" and isinstance(d.document, dict) for e in d.document.get("lean") or []]
    assert len({i for i, _ in bound}) >= 8
    assert all(t in declared for _, t in bound)


def test_an_undeclared_statement_is_an_error(tmp_path):
    out = _issues(tmp_path, statement="Atlas.Statements.D1.no_such_statement")
    assert "names Lean statement 'Atlas.Statements.D1.no_such_statement', which is not declared" in out


def test_a_binding_without_a_statement_fails_the_schema(tmp_path):
    root = tmp_path / "t"
    shutil.copytree(MINI, root)
    text = LINK.format(label="DERIVED", theorem="Atlas.Derivations.D1.n3_stable", statement="x", inputs="src.fixture")
    (root / "atlas" / "links" / "l.bound.yaml").write_text(text.replace("    statement: x\n", ""), encoding="utf-8")
    out = "\n".join(str(i) for i in validate_root(root).issues)
    assert "statement" in out


@pytest.mark.parametrize("layer", [None, "proved"])
def test_a_binding_needs_a_known_layer(tmp_path, layer):
    root = tmp_path / "t"
    shutil.copytree(MINI, root)
    text = LINK.format(label="DERIVED", theorem="Atlas.Derivations.D1.n3_stable",
                       statement="Atlas.Statements.D1.n3_stable", inputs="src.fixture")
    text = text.replace("    layer: core\n", "" if layer is None else f"    layer: {layer}\n")
    (root / "atlas" / "links" / "l.bound.yaml").write_text(text, encoding="utf-8")
    out = "\n".join(str(i) for i in validate_root(root).issues)
    assert "layer" in out
