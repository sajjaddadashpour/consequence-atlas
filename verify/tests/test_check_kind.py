"""confirmed[].how: the kind of check (proved, sourced, modelled) and the evidence behind it."""

from __future__ import annotations

import shutil
import tempfile
from pathlib import Path

from verify import teams
from verify.validate import validate_root

MINI = Path(__file__).parent / "fixtures" / "good" / "mini"
RIVAL_SET = Path(__file__).parent / "fixtures" / "good" / "rival-set"

LINK = """id: l.kind
from: s.from-node
to: s.to-node
label: DERIVED
condition: "dial_fixture > 0"
sources:
  - src.fixture
lean:
  - theorem: Atlas.Derivations.D1.n3_stable
    statement: Atlas.Statements.D1.n3_stable
    layer: core
    shows: "what it states"
    inputs: [src.fixture]
confirmed:
- team: claude
  by: gardening
  date: '2026-12-18'
  checked: [numbers]
{entry}"""


def _issues(tmp_path: Path, entry: str, *, extra_files: dict[str, str] | None = None, link: str = LINK) -> str:
    root = Path(tempfile.mkdtemp(dir=tmp_path)) / "t"
    shutil.copytree(MINI, root)
    for rel, text in (extra_files or {}).items():
        (root / rel).parent.mkdir(parents=True, exist_ok=True)
        (root / rel).write_text(text, encoding="utf-8")
    (root / "atlas" / "links" / "l.kind.yaml").write_text(link.format(entry=entry), encoding="utf-8")
    return "\n".join(str(i) for i in validate_root(root).issues)


def test_an_entry_without_how_stays_valid(tmp_path):
    assert _issues(tmp_path, "") == ""


def test_proved_with_a_bound_theorem(tmp_path):
    entry = "  how: proved\n  evidence:\n    theorems: [Atlas.Derivations.D1.n3_stable]\n"
    assert _issues(tmp_path, entry) == ""


def test_proved_needs_a_theorem_from_the_links_own_lean_list(tmp_path):
    entry = "  how: proved\n  evidence:\n    theorems: [Atlas.Derivations.D1.n2_stable]\n"
    assert "not in this link's lean list: 'Atlas.Derivations.D1.n2_stable'" in _issues(tmp_path, entry)


def test_proved_refuses_a_theorem_that_rests_on_a_cited_or_measured_input(tmp_path):
    entry = "  how: proved\n  evidence:\n    theorems: [Atlas.Derivations.D1.n3_stable, Atlas.Derivations.D1.n5_only_maximum]\n"
    second = LINK.replace("confirmed:", '''  - theorem: Atlas.Derivations.D1.n5_only_maximum
    statement: Atlas.Statements.D1.n5_only_maximum
    layer: {layer}
    shows: "what it states"
    inputs: [src.fixture]
confirmed:''')
    for layer in ("borrowed", "measured"):
        out = _issues(tmp_path, entry, link=second.replace("{layer}", layer))
        assert f"rest on a cited or measured input: 'Atlas.Derivations.D1.n5_only_maximum' ({layer});" in out
    assert _issues(tmp_path, entry, link=second.replace("{layer}", "core")) == ""


def test_sourced_needs_a_cited_source_a_place_and_a_quote(tmp_path):
    ok = "  how: sourced\n  evidence:\n    source: src.fixture\n    where: p. 3, eq. 2\n    quote: the claim\n"
    assert _issues(tmp_path, ok) == ""
    other = ok.replace("source: src.fixture", "source: src.other")
    assert "names source 'src.other', which this record does not cite" in _issues(tmp_path, other)
    no_quote = "  how: sourced\n  evidence:\n    source: src.fixture\n    where: p. 3\n"
    assert "quote" in _issues(tmp_path, no_quote)


def test_modelled_needs_a_script_in_the_repository(tmp_path):
    entry = "  how: modelled\n  evidence:\n    rerun: tools/rerun.py\n    result: same numbers\n"
    assert "not a file in this repository" in _issues(tmp_path, entry)
    assert _issues(tmp_path, entry, extra_files={"tools/rerun.py": "print(1)\n"}) == ""
    escape = entry.replace("tools/rerun.py", "../outside.py")
    assert "not a file in this repository" in _issues(tmp_path, escape, extra_files={"../outside.py": ""})


def test_how_needs_evidence_and_evidence_needs_how(tmp_path):
    assert "evidence" in _issues(tmp_path, "  how: sourced\n")
    assert _issues(tmp_path, "  evidence:\n    source: src.fixture\n") != ""


def test_proved_is_only_for_links(tmp_path):
    root = tmp_path / "t"
    shutil.copytree(RIVAL_SET, root)
    target = sorted((root / "atlas" / "crosslinks").glob("*.yaml"))[0]
    target.write_text(target.read_text(encoding="utf-8") + "confirmed:\n- team: claude\n  by: g\n  date: '2026-12-18'\n"
                      "  checked: [label]\n  how: proved\n  evidence:\n    theorems: [Atlas.Derivations.D1.n3_stable]\n",
                      encoding="utf-8")
    out = "\n".join(str(i) for i in validate_root(root).issues)
    assert "how=proved is for links that name Lean theorems; a crosslink has none" in out


def test_badge_carries_the_mark_words():
    entry = {"team": "claude", "by": "g", "date": "2026-12-18", "checked": ["sources"], "how": "sourced",
             "evidence": {"source": "s", "where": "p. 1", "quote": "q"}}
    b = teams.badge([entry], {"claude": "Claude"})
    assert b == {"team": "Claude", "date": "2026-12-18", "checked": ["sources"], "how": "sourced", "mark": "Sourced"}
    plain = teams.badge([{**entry, "how": None}], {})
    assert "mark" not in plain
    assert teams.MARKS == {"proved": "Proved", "sourced": "Sourced", "modelled": "Modelled by us"}
    assert teams.NOT_CHECKED == "Not checked yet"
