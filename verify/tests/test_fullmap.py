"""The full map holds every relation written in the files, and nothing else."""

from __future__ import annotations

import json
from collections import Counter
from functools import lru_cache
from pathlib import Path

from verify.gen_fullmap import CLASSES, build_fullmap, check, dumps

REPO = Path(__file__).resolve().parents[2]


@lru_cache(maxsize=1)
def _map():
    return build_fullmap(REPO)


def test_fullmap_is_deterministic():
    assert dumps(build_fullmap(REPO)) == dumps(build_fullmap(REPO))


def test_fullmap_passes_its_own_check():
    check(json.loads(dumps(_map())), REPO)


def test_every_edge_endpoint_is_a_node():
    doc = _map()
    ids = {n["id"] for n in doc["nodes"]}
    assert len(ids) == len(doc["nodes"])
    for edge in doc["edges"]:
        assert edge["source"] in ids, edge["id"]
        assert edge["target"] in ids, edge["id"]
    assert doc["coverage"]["unresolved_refs"] == []


def test_every_edge_traces_to_a_source_file():
    doc = _map()
    for edge in doc["edges"]:
        assert edge["sources"], edge["id"]
        for src in edge["sources"]:
            assert (REPO / src["file"]).is_file(), (edge["id"], src)
            assert src["field"], edge["id"]
        assert edge["class"] in CLASSES
        assert edge["mentions"] >= len(edge["sources"])


def test_counts_match_the_inventory():
    doc = _map()
    c = doc["counts"]
    assert c["nodes"] == len(doc["nodes"])
    assert c["edges"] == len(doc["edges"])
    assert c["edges_by_relation"] == dict(sorted(Counter(e["relation"] for e in doc["edges"]).items()))
    assert sum(c["edges_by_class"].values()) == c["edges"]
    mentions = Counter()
    for edge in doc["edges"]:
        mentions[edge["relation"]] += edge["mentions"]
    drawn = {k: v for k, v in doc["inventory"].items() if "not drawn" not in k}
    assert drawn == dict(sorted(mentions.items()))
    assert c["relations_in_files"] == sum(drawn.values())


def test_every_record_in_the_repo_is_a_node():
    doc = _map()
    kinds = doc["counts"]["nodes_by_kind"]
    cards = len(list((REPO / "cards").rglob("card.json")))
    dead = len(list((REPO / "dead-ends").rglob("card.json")))
    assert kinds["card"] == cards
    assert kinds["dead-end"] == dead
    assert kinds["crosslink"] == len(list((REPO / "atlas" / "crosslinks").glob("*.yaml")))
    assert kinds["stage"] == len(list((REPO / "atlas" / "stages").glob("*.yaml")))
    assert kinds["atlas-link"] == len(list((REPO / "atlas" / "links").glob("*.yaml")))
    assert kinds["dial"] == len(list((REPO / "dials").glob("*.yaml")))
    assert kinds["program"] == len(list((REPO / "atlas" / "attempts" / "programs").glob("*.yaml")))
    assert kinds["test"] == len(list((REPO / "atlas" / "attempts" / "tests").glob("*.yaml")))


def test_every_node_has_field_label_and_kind_keys():
    for node in _map()["nodes"]:
        assert node["field"], node["id"]
        assert "label" in node and node["kind"], node["id"]
        assert node["field_source"] in {"file", "kind-default"}


def test_stage_chain_edges_are_all_present_and_causal():
    doc = _map()
    rel = doc["counts"]["edges_by_relation"]
    assert rel["link-from"] == rel["link-to"] == doc["counts"]["nodes_by_kind"]["atlas-link"]
    for edge in doc["edges"]:
        if edge["relation"] in {"link-from", "link-to", "stage-requires", "dial-constrains"}:
            assert edge["class"] == "causal"


def test_analogy_crosslinks_are_never_causal():
    doc = _map()
    analogy = {n["id"] for n in doc["nodes"] if n["kind"] == "crosslink" and (n.get("support") == "analogy" or n["label"] == "ANALOGY-ONLY")}
    assert analogy
    for edge in doc["edges"]:
        if edge["source"] in analogy or edge["target"] in analogy:
            assert edge["class"] != "causal", edge["id"]


def test_coverage_lists_holes():
    doc = _map()
    cov = doc["coverage"]
    assert len(cov["orphans"]) == doc["counts"]["orphans"]
    for orphan in cov["orphans"]:
        node = next(n for n in doc["nodes"] if n["id"] == orphan["id"])
        assert node["degree"] == 0
    assert all(p["total"] == 0 for p in cov["field_pairs"] if p["fields"] in cov["empty_cross_field_pairs"])
    assert sum(cov["component_sizes"]) == doc["counts"]["nodes"]


def test_site_build_writes_fullmap(tmp_path):
    import subprocess
    import sys

    out = tmp_path / "site"
    subprocess.run([sys.executable, str(REPO / "site" / "build.py"), "--out", str(out)], check=True, cwd=REPO)
    doc = json.loads((out / "data" / "fullmap.json").read_text(encoding="utf-8"))
    assert doc["format"] == "consequence-atlas-fullmap"
    assert doc["counts"] == _map()["counts"]
    html = (out / "fullmap.html").read_text(encoding="utf-8")
    assert 'src="fullmap.js?v=' in html and "{{" not in html
    assert (out / "fullmap.js").is_file() and (out / "fullmap.css").is_file()
    for page in ("index.html", "registry.html", "graph.html"):
        assert 'href="fullmap.html"' in (out / page).read_text(encoding="utf-8"), page
    js = (out / "fullmap.js").read_text(encoding="utf-8")
    assert "https://" not in js and "import " not in js
    assert 'cache: "no-cache"' in js


def test_causal_count_splits_hub_edges_from_record_claims():
    c = _map()["counts"]
    assert c["causal_hub_edges"] + c["causal_record_edges"] == c["edges_by_class"]["causal"]
    hub = sum(1 for e in _map()["edges"] if e["class"] == "causal" and e["source"].startswith("field:") or
              e["class"] == "causal" and e["target"].startswith("field:"))
    assert hub == c["causal_hub_edges"]
