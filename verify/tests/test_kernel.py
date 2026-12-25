"""Checking kernel step 1 (verify/kernel.py) and the gardener queue's --by-weight ranking."""

from __future__ import annotations

import json
import shutil
import subprocess
import sys
from pathlib import Path

import pytest

from verify import kernel

REPO = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(REPO / "tools"))

import garden_queue  # noqa: E402

SOURCES = {
    "paper": {"id": "paper", "identifier": "doi:10.1/x"},
    "derive.d1": {"id": "derive.d1", "identifier": "url:https://github.com/sajjaddadashpour/consequence-atlas/x"},
    "derive.d4": {"id": "derive.d4", "identifier": "url:https://github.com/sajjaddadashpour/consequence-atlas/y"},
    "lockfile": {"id": "lockfile", "identifier": "url:https://example.org/lock", "kind": "internal-record"},
}
LEAN = {"derive.d1": "Lean d1"}


def _x(rid: str, refs=(), **extra) -> tuple[str, dict]:
    return "crosslink", {"id": rid, "a": {"refs": list(refs)}, "b": {"refs": []}, **extra}


def _link(rid: str, frm: str, to: str, **extra) -> tuple[str, dict]:
    return "link", {"id": rid, "from": frm, "to": to, **extra}


# --- edges and weight -------------------------------------------------------------------------


def test_weight_counts_every_record_resting_on_it_at_any_depth():
    records = dict([
        ("base", _x("base")),
        ("mid", _x("mid", ["base"])),
        ("top1", _x("top1", ["mid"])),
        ("top2", _x("top2", ["mid", "base"])),
    ])
    deps = kernel.dependency_graph(records)
    w = kernel.weights(deps)
    assert w["base"] == (3, 2)  # mid, top1, top2; directly mid and top2
    assert w["mid"] == (2, 2)
    assert w["top1"] == (0, 0)


def test_typed_depends_on_replaces_legacy_refs_and_rivals_and_illustrations_are_skipped():
    records = dict([
        ("t", _x("t")), ("r", _x("r")), ("i", _x("i")), ("legacy", _x("legacy")),
        ("typed", _x("typed", ["legacy"], depends_on=["t"])),
        ("untyped", _x("untyped", ["r", "i", "legacy"], rivals=["r"], illustrates=[{"ref": "i"}])),
    ])
    deps = kernel.dependency_graph(records)
    assert deps["typed"] == {"t"}
    assert deps["untyped"] == {"legacy"}


def test_question_hubs_are_neither_end_of_an_edge():
    records = dict([
        ("hub", _x("hub", ["ans"], rival_role="question")),
        ("ans", _x("ans", ["hub"], rival_role="rival")),
        ("q", ("question", {"id": "q"})),
        ("ans2", _x("ans2", ["q"])),
    ])
    deps = kernel.dependency_graph(records)
    assert deps == {"hub": set(), "ans": set(), "q": set(), "ans2": set()}
    assert kernel.route(*records["hub"], SOURCES, LEAN)[0] == kernel.NONE


def test_chain_link_rests_on_every_link_into_its_starting_stage():
    records = dict([
        ("l1", _link("l1", "s0", "s1")),
        ("l1b", _link("l1b", "d.dial", "s1")),
        ("l2", _link("l2", "s1", "s2")),
        ("l3", _link("l3", "s2", "s3")),
    ])
    deps = kernel.dependency_graph(records)
    assert deps["l2"] == {"l1", "l1b"} and deps["l3"] == {"l2"}
    assert kernel.weights(deps)["l1"] == (2, 1)


def test_cycles_terminate_and_never_count_a_record_on_itself():
    records = dict([("a", _x("a", ["b"])), ("b", _x("b", ["a"]))])
    assert kernel.weights(kernel.dependency_graph(records)) == {"a": (1, 1), "b": (1, 1)}


# --- route ------------------------------------------------------------------------------------


@pytest.mark.parametrize("kind,doc,expected", [
    ("link", {"label": "DERIVED", "sources": ["derive.d1"]}, kernel.PROOF),
    ("link", {"label": "DERIVED", "sources": ["derive.d4"]}, kernel.MODEL),
    ("link", {"label": "DERIVED-UNDER-ASSUMPTION", "sources": ["derive.d1", "paper"]}, kernel.PROOF_SOURCE),
    ("link", {"label": "IMPORTED", "sources": ["paper"]}, kernel.SOURCE),
    ("link", {"label": "ASSUMED", "sources": ["paper"]}, kernel.REVIEW),
    ("card", {"label": "CONJECTURE"}, kernel.MODEL),
    ("attempt", {"kind": "test-record", "sources": ["paper"]}, kernel.MODEL),
    ("attempt", {"kind": "program", "sources": ["paper"]}, kernel.SOURCE),
    ("attempt", {"kind": "hypothesis", "sources": []}, kernel.REVIEW),
    ("crosslink", {"support": "mathematics", "sources": ["paper"]}, kernel.PROOF_SOURCE),
    ("crosslink", {"support": "mechanism", "link_type": "same-mathematics", "sources": []}, kernel.PROOF),
    ("crosslink", {"support": "mechanism", "sources": ["paper", "lockfile"]}, kernel.SOURCE),
    ("crosslink", {"support": "mechanism", "sources": ["lockfile"]}, kernel.MODEL),
    ("crosslink", {"support": "analogy", "label": "ANALOGY-ONLY", "sources": ["paper"]}, kernel.REVIEW),
    ("crosslink", {"support": "mechanism", "sources": []}, kernel.REVIEW),
    ("question", {}, kernel.NONE),
])
def test_route(kind, doc, expected):
    code, words = kernel.route(kind, doc, SOURCES, LEAN)
    assert code == expected and words


def test_route_names_the_lean_file_when_one_exists():
    words = kernel.route("link", {"label": "DERIVED", "sources": ["derive.d1"]}, SOURCES, LEAN)[1]
    assert words.startswith("Proof: Lean d1")


def test_lean_files_found_in_this_repository():
    lean = kernel.lean_files(REPO)
    assert lean.get("derive.d1") == "Lean d1"
    assert "derive.us27" not in lean  # a simulation, approved by reproduction, not by proof


# --- the ranked queue -------------------------------------------------------------------------


def _write(root: Path, rel: str, text: str) -> None:
    path = root / rel
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(text, encoding="utf-8")


def _commit(root: Path, msg: str, date: str) -> None:
    env_date = f"{date}T12:00:00"
    subprocess.run(["git", "-C", str(root), "add", "-A"], check=True)
    subprocess.run(["git", "-C", str(root), "-c", "commit.gpgsign=false", "commit", "-q", "-m", msg], check=True,
                   env={"GIT_AUTHOR_NAME": "t", "GIT_AUTHOR_EMAIL": "t@t", "GIT_COMMITTER_NAME": "t",
                        "GIT_COMMITTER_EMAIL": "t@t", "PATH": "/usr/bin:/bin:/usr/local/bin",
                        "GIT_AUTHOR_DATE": env_date, "GIT_COMMITTER_DATE": env_date})


LINK = "id: {id}\nfrom: {frm}\nto: {to}\nlabel: {label}\nsources: [paper]\nstatus: active\n"
CHECK = "confirmed:\n- team: claude\n  by: gardening\n  date: '{date}'\n  checked: [sources]\n"


def _atlas(root: Path) -> None:
    _write(root, "sources/sources.json", json.dumps(list(SOURCES.values())))
    _write(root, "atlas/stages/s0.yaml", "id: s0\n")
    _write(root, "atlas/links/a.yaml", LINK.format(id="l.a", frm="s0", to="s1", label="IMPORTED"))
    _write(root, "atlas/links/b.yaml", LINK.format(id="l.b", frm="s1", to="s2", label="CONJECTURE"))
    _write(root, "atlas/links/c.yaml", LINK.format(id="l.c", frm="s2", to="s3", label="CONJECTURE"))
    _write(root, "atlas/links/d.yaml", LINK.format(id="l.d", frm="s9", to="s10", label="CONJECTURE"))
    _write(root, "atlas/links/e.yaml", LINK.format(id="l.e", frm="s8", to="s9", label="CONJECTURE"))


def test_by_weight_without_history_ranks_by_weight_and_skips_the_lanes(tmp_path):
    root = tmp_path / "t"
    _atlas(root)
    result = garden_queue.by_weight(root)
    assert result["history"] is False
    ids = [r["id"] for r in result["queue"]]
    assert ids[:3] == ["l.a", "l.b", "l.e"]  # weights 2, 1, 1; IMPORTED outranks nothing here by label
    assert {r["lane"] for r in result["queue"]} == {"not confirmed"}
    top = result["queue"][0]
    assert (top["weight"], top["direct"], top["route"]) == (2, 1, kernel.SOURCE)


def test_by_weight_lanes_from_history(tmp_path):
    if shutil.which("git") is None:
        pytest.skip("git not installed")
    root = tmp_path / "t"
    root.mkdir()
    subprocess.run(["git", "-C", str(root), "init", "-q"], check=True)
    _atlas(root)
    _commit(root, "add", "2026-12-10")
    # l.d is checked; the commit that adds the check also fixes its text: still checked.
    _write(root, "atlas/links/d.yaml", LINK.format(id="l.d", frm="s9", to="s10", label="CONJECTURE")
           + "notes: fixed\n" + CHECK.format(date="2026-12-11"))
    # l.e is checked, then edited later: back in the queue.
    _write(root, "atlas/links/e.yaml", LINK.format(id="l.e", frm="s8", to="s9", label="CONJECTURE")
           + CHECK.format(date="2026-12-11"))
    _commit(root, "garden", "2026-12-12")
    _write(root, "atlas/links/e.yaml", LINK.format(id="l.e", frm="s8", to="s9", label="CONJECTURE")
           + "notes: changed\n" + CHECK.format(date="2026-12-11"))
    # a link created low and raised later is not "created high"; one created high is.
    _write(root, "atlas/links/f.yaml", LINK.format(id="l.f", frm="s20", to="s21", label="DERIVED"))
    _write(root, "atlas/links/b.yaml", LINK.format(id="l.b", frm="s1", to="s2", label="IMPORTED"))
    _commit(root, "edit", "2026-12-14")

    result = garden_queue.by_weight(root)
    assert result["history"] is True
    by_id = {r["id"]: r for r in result["queue"]}
    assert "l.d" not in by_id
    assert by_id["l.e"]["lane"] == "changed since checked"
    assert by_id["l.e"]["why"] == "edited 2026-12-14, checked 2026-12-11"
    assert by_id["l.a"]["lane"] == "high and unchecked" and by_id["l.a"]["why"] == "created at IMPORTED"
    assert by_id["l.f"]["lane"] == "high and unchecked"
    assert by_id["l.b"]["lane"] == "not confirmed"
    order = [r["id"] for r in result["queue"]]
    assert order.index("l.a") < order.index("l.f")  # heavier first within a lane
    assert order.index("l.f") < order.index("l.e") < order.index("l.b")


def test_by_weight_cli(tmp_path, capsys):
    root = tmp_path / "t"
    _atlas(root)
    assert garden_queue.main(["--root", str(root), "--by-weight", "--json", "--limit", "1", "--no-history"]) == 0
    data = json.loads(capsys.readouterr().out)
    assert [r["id"] for r in data["queue"]] == ["l.a"]
    assert garden_queue.main(["--root", str(root), "--by-weight", "--no-history"]) == 0
    out = capsys.readouterr().out
    assert out.startswith("# Gardener queue, by weight")
    assert "| 1 | `l.a` | link | IMPORTED | 2 (1) | not confirmed | Source: open the cited paper |" in out


def test_by_weight_reads_but_never_writes(tmp_path):
    root = tmp_path / "t"
    _atlas(root)
    before = {p: p.read_bytes() for p in root.rglob("*") if p.is_file()}
    garden_queue.by_weight(root)
    assert {p: p.read_bytes() for p in root.rglob("*") if p.is_file()} == before


def test_by_weight_runs_on_the_repository():
    result = garden_queue.by_weight(REPO, use_history=False)
    assert result["queue"]
    assert all(r["route"] in kernel.ROUTES and r["route"] != kernel.NONE for r in result["queue"])
    weights = [r["weight"] for r in result["queue"]]
    assert weights == sorted(weights, reverse=True)  # one lane without history: heaviest first


def test_route_names_the_theorems_a_link_binds():
    doc = {"label": "DERIVED", "sources": ["derive.d1"],
           "lean": [{"theorem": "Atlas.Derivations.D1.n3_stable"}, {"theorem": "Atlas.Derivations.D1.n2_stable"}]}
    assert kernel.route("link", doc, SOURCES, LEAN) == (kernel.PROOF, "Proof: Lean D1.n3_stable, D1.n2_stable")
    unbound = {"label": "DERIVED", "sources": ["derive.d1"]}
    assert kernel.route("link", unbound, SOURCES, LEAN)[1] == "Proof: Lean d1 (no theorem named on the link yet)"
    # A derivation with no Lean file but a named theorem is still a proof route, not a model rerun.
    assert kernel.route("link", {**doc, "sources": ["derive.d4"]}, SOURCES, LEAN)[0] == kernel.PROOF


def test_mark_reads_the_newest_confirmation():
    assert kernel.mark({}) == "Not checked yet"
    old = {"team": "claude", "date": "2026-12-01", "how": "sourced"}
    new = {"team": "claude", "date": "2026-12-19"}
    assert kernel.mark({"confirmed": [old]}) == "Sourced"
    assert kernel.mark({"confirmed": [old, new]}) == "Checked, kind not recorded"
    assert kernel.mark({"confirmed": [{"date": "2026-12-19", "how": "proved"}]}) == "Proved"


def test_kernel_mark_words_match_the_site():
    from verify import teams
    assert kernel.MARKS == teams.MARKS


STMT = "/-- {doc} -/\ndef n : Prop :=\n  {body}\n"
BOUND = ("lean:\n- theorem: Atlas.Derivations.D1.n\n  statement: Atlas.Statements.D1.n\n"
         "  shows: \"x\"\n  inputs: [paper]\n")


def test_a_statement_edited_after_the_check_sends_the_link_back(tmp_path):
    if shutil.which("git") is None:
        pytest.skip("git not installed")
    root = tmp_path / "t"
    root.mkdir()
    subprocess.run(["git", "-C", str(root), "init", "-q"], check=True)
    _atlas(root)
    derived = LINK.format(id="l.g", frm="s30", to="s31", label="DERIVED") + BOUND
    plain = LINK.format(id="l.h", frm="s40", to="s41", label="DERIVED") + BOUND.replace("D1", "D2")
    _write(root, "atlas/links/g.yaml", derived)
    _write(root, "atlas/links/h.yaml", plain)
    _write(root, "lean/AtlasRules/Statements/D1.lean", STMT.format(doc="x", body="1 < 2"))
    _commit(root, "add", "2026-12-10")
    _write(root, "atlas/links/g.yaml", derived + CHECK.format(date="2026-12-11"))
    _write(root, "atlas/links/h.yaml", plain + CHECK.format(date="2026-12-11"))
    _commit(root, "garden", "2026-12-11")
    # l.g's statement is weakened after its check; l.h's statement file is created only now.
    _write(root, "lean/AtlasRules/Statements/D1.lean", STMT.format(doc="x", body="1 ≤ 2"))
    _write(root, "lean/AtlasRules/Statements/D2.lean", STMT.format(doc="x", body="1 < 2"))
    _commit(root, "edit statements", "2026-12-15")

    result = garden_queue.by_weight(root)
    by_id = {r["id"]: r for r in result["queue"]}
    assert by_id["l.g"]["lane"] == "changed since checked"
    assert by_id["l.g"]["why"] == "statement edited 2026-12-15, checked 2026-12-11"
    assert "l.h" not in by_id  # still checked: a new statement file is not an edit of the claim


def test_statement_text_reads_one_definition():
    src = "namespace X\n\n" + STMT.format(doc="a", body="1 < 2") + "\n/-- b -/\ndef m : Prop :=\n  True\n"
    assert kernel.statement_text(src, "Atlas.Statements.D1.n") == "/-- a -/\ndef n : Prop :=\n  1 < 2"
    assert kernel.statement_text(src, "Atlas.Statements.D1.zz") is None
    assert kernel.statement_text(None, "Atlas.Statements.D1.n") is None


def test_chain_layer_is_the_weakest_bound_layer_beneath():
    """Step 3: a chain's layer is the weakest layer over every bound theorem at any depth beneath it;
    records beneath with no theorem are counted, not covered."""
    def link(*layers):
        return ("link", {"lean": [{"theorem": "t", "layer": x} for x in layers]})
    records = {"top": ("link", {}), "mid": link("core"), "low": link("measured", "core"),
               "side": link("borrowed"), "bare": ("link", {}), "alone": ("link", {})}
    deps = {"top": {"mid", "side"}, "mid": {"low", "bare"}, "low": set(), "side": set(), "bare": set(),
            "alone": set()}
    got = kernel.chain_layers(records, deps)
    assert got["top"] == {"layer": "measured", "unproved": 2, "numbers": []}
    assert got["mid"] == {"layer": "measured", "unproved": 1, "numbers": []}
    assert got["side"] == {"layer": "borrowed", "unproved": 0, "numbers": []}
    assert "alone" not in got and "bare" not in got
    assert kernel.weakest_layer([]) == "core"


def test_chain_layers_pass_the_local_check_on_the_atlas():
    """`Atlas.weakest_layer` turns the local check into the promise for any depth; the kernel's
    chain layers on the real graph must pass that local check."""
    from verify.validate import validate_root
    records = {d.document["id"]: (d.kind, d.document) for d in validate_root(REPO).documents
               if isinstance(d.document, dict) and isinstance(d.document.get("id"), str)}
    deps = kernel.dependency_graph(records)
    chains = kernel.chain_layers(records, deps)
    assert chains
    own = {rid: kernel.own_layer(doc) for rid, (_, doc) in records.items()}
    mark = {rid: c["layer"] for rid, c in chains.items()}
    assert kernel.layers_locally_ok(own, deps, mark)
    bad = dict(mark)
    above = next(a for a, ds in deps.items() if any(mark.get(b, "core") != "core" for b in ds))
    bad[above] = "core"
    assert not kernel.layers_locally_ok(own, deps, bad)
def test_grounded_extension_small_frameworks():
    """The least fixed point, reached from the empty set (`Atlas.Defeasible.AF.In`)."""
    assert kernel.grounded({"a", "b", "c"}, {("a", "b"), ("b", "c")}) == {"a", "c"}
    assert kernel.grounded({"a", "b"}, {("a", "b"), ("b", "a")}) == set()
    assert kernel.grounded({"o", "r"}, {("o", "o"), ("o", "r")}) == set()
    assert kernel.grounded({"d", "r", "s"}, {("d", "r"), ("r", "s")}) == {"d", "s"}


def test_rival_standing_agrees_with_the_lean_theorems_on_the_atlas():
    """On every rival set in the atlas, the kernel's standing is what Defeasible.lean proves for
    any rival set: in an exclusive set nothing is undefeated, a killed rival is defeated and any
    other rival is open (`exclusive_nothing_stands`, `met_beaten`, `exclusive_unmet_open`); in a
    combinable set a rival is undefeated exactly while it is not killed (`combinable_stands_iff`);
    the other branch is always open (`other_never_stands`)."""
    from verify.validate import validate_root
    records = {d.document["id"]: (d.kind, d.document) for d in validate_root(REPO).documents
               if isinstance(d.document, dict) and isinstance(d.document.get("id"), str)}
    sets = kernel.rival_sets(records)
    assert len(sets) > 10
    for q, s in sets.items():
        got = kernel.rival_standing(s)
        assert s["other"] and got[s["other"]] == "open", q
        for r in s["rivals"]:
            killed = r in s["killed"]
            if s["relation"] == "exclusive":
                want = "defeated" if killed else "open"
            else:
                want = "defeated" if killed else "undefeated"
            assert got[r] == want, (q, r, got[r], want)
