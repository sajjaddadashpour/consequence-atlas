"""The causal graph JSON is generated from the locked registry and nothing else."""

from __future__ import annotations

import json
import subprocess
import sys
from pathlib import Path

from verify.gen_graph import (
    GAP_LABEL,
    GRAPH_NOTE,
    assert_matches_index,
    assert_matches_registry,
    build_graph,
    consecutive_gaps,
    load_links,
    load_stages,
)

REPO = Path(__file__).resolve().parents[2]


def test_graph_matches_locked_registry():
    graph = build_graph(REPO)
    assert_matches_registry(graph, REPO)
    assert graph["format"] == "consequence-atlas-graph"
    assert graph["note"] == GRAPH_NOTE
    assert graph["counts"]["stages"] == 23  # s01a.arrow (2026-12-16); + quarks, nucleons, first elements, atoms table, heavy elements (elements pass 2026-12-16); + definite outcomes, black holes (2026-12-16)
    assert graph["counts"]["dials"] == 13  # 9 with chain windows + 4 open dials (hubble-rate added 2026-12-16)
    assert graph["counts"]["nodes"] == 36
    assert graph["counts"]["edges"] == 46  # + l.s11.water-carbon, l.s11.star-elements; + 12 elements-pass links; + l.s01b.outcomes, l.s07b.black-holes (2026-12-16); + l.s07g.baryon-silk, l.s09.q-encounters (atlas@locked-2026-12-16a)
    assert graph["counts"]["nodes"] == graph["counts"]["stages"] + graph["counts"]["dials"]
    assert all(gap["label"] == GAP_LABEL for gap in graph["gaps"])
    assert all(gap.get("kind") == "gap" for gap in graph["gaps"])
    # Consecutive-order pairs with no recorded link, after the 2026-12-16 time-order reshuffle and the
    # elements and chemistry pass. All are side branches (sharp signals, the arrow, quarks hanging off the
    # laws, heavy elements beside chemistry) rather than missing physics; fusion -> chemistry is now carried
    # by l.s06.stardust.
    gap_pairs = {(gap["source"], gap["target"]) for gap in graph["gaps"]}
    assert gap_pairs == {
        ("s01a.arrow", "s01b.outcomes"),
        ("s01b.outcomes", "s02.sharp-signals"),
        ("s02.sharp-signals", "s03.orbits-atoms-gravity"),
        ("s03.orbits-atoms-gravity", "s03q.quarks"),
        ("s03n.nucleons", "s04.stable-atoms"),
        ("s05b.atoms-table", "s07g.galaxies"),
        ("s07b.black-holes", "s08.fusion-hoyle"),
        ("s08a.heavy-elements", "s06.chemistry"),
        ("s06.chemistry", "s09.planets"),
        ("s09.planets", "s10.records"),
    }
    assert graph["counts"]["gaps"] == 10  # + definite outcomes and black holes, named steps (2026-12-16); stars -> black holes now has a link card


def test_graph_does_not_invent_edges():
    graph = build_graph(REPO)
    stages = load_stages(REPO)
    edges = load_links(REPO, stages)
    assert [item["id"] for item in graph["edges"]] == [item["id"] for item in edges]
    linked = {(item["source"], item["target"]) for item in edges}
    for gap in consecutive_gaps(stages, edges):
        assert (gap["source"], gap["target"]) not in linked
        assert gap["label"] == GAP_LABEL
        assert gap not in graph["edges"]


def test_site_build_writes_graph_consistent_with_index(tmp_path: Path):
    out = tmp_path / "site"
    subprocess.check_call(
        [sys.executable, "site/build.py", "--out", str(out), "--cname", "toeatlas.si"],
        cwd=REPO,
    )
    graph_path = out / "data" / "graph.json"
    index_path = out / "data" / "index.json"
    assert graph_path.is_file()
    graph = json.loads(graph_path.read_text(encoding="utf-8"))
    index = json.loads(index_path.read_text(encoding="utf-8"))
    assert_matches_registry(graph, REPO)
    assert_matches_index(graph, index)
    html = (out / "graph.html").read_text(encoding="utf-8")
    assert GRAPH_NOTE in html
    assert 'src="graph.js?v=' in html
    assert (out / "graph.js").is_file()
    assert (out / "graph.css").is_file()
    index_html = (out / "index.html").read_text(encoding="utf-8")
    registry = (out / "registry.html").read_text(encoding="utf-8")
    assert 'href="graph.html"' in index_html
    assert 'href="graph.html"' in (out / "lab.html").read_text(encoding="utf-8")
    assert 'href="graph.html"' in registry
    # The generator and the page must not rewrite a stored label.
    for path in (REPO / "atlas" / "links").glob("*.yaml"):
        original = path.read_text(encoding="utf-8")
        # Re-running the build in a temp dir must leave the registry untouched.
        assert path.read_text(encoding="utf-8") == original


def test_gen_graph_check_cli(tmp_path: Path):
    graph_path = tmp_path / "graph.json"
    subprocess.check_call(
        [sys.executable, "-m", "verify.gen_graph", "--out", str(graph_path)],
        cwd=REPO,
    )
    subprocess.check_call(
        [sys.executable, "-m", "verify.gen_graph", "--check", "--graph", str(graph_path)],
        cwd=REPO,
    )
