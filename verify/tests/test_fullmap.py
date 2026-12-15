"""The full map holds every relation written in the files, and nothing else."""

from __future__ import annotations

import json
from collections import Counter
from functools import lru_cache
from pathlib import Path

from ruamel.yaml import YAML

from verify.gen_fullmap import CLASSES, build_fullmap, check, crosslink_class, dumps, gaps_markdown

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
        if edge["relation"] in {"link-from", "link-to", "stage-requires"}:
            assert edge["class"] == "causal"
        if edge["relation"] == "dial-constrains":
            assert edge["class"] == "constraint"


def test_analogy_crosslinks_are_never_causal():
    doc = _map()
    analogy = {n["id"] for n in doc["nodes"] if n["kind"] == "crosslink" and (n.get("support") == "analogy" or n["label"] == "ANALOGY-ONLY")}
    assert analogy
    for edge in doc["edges"]:
        if edge["source"] in analogy or edge["target"] in analogy:
            assert edge["class"] not in ("causal", "constraint"), edge["id"]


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
    for page in ("index.html", "lab.html", "registry.html", "graph.html"):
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


def _typed_crosslinks():
    loader = YAML(typ="safe")
    return {d["id"]: d for p in sorted((REPO / "atlas" / "crosslinks").glob("*.yaml")) for d in [loader.load(p.read_text(encoding="utf-8"))]}


def test_constrains_is_its_own_class_not_causal():
    assert "constraint" in CLASSES
    xs = _typed_crosslinks()
    n_constrains = sum(1 for d in xs.values() if d.get("link_type") == "constrains" and d.get("support") != "analogy")
    assert n_constrains > 0
    doc = _map()
    c = doc["counts"]
    # Every crosslink typed constrains is in the constraint class, whatever its `claim` says.
    for cid, d in xs.items():
        klass, basis = crosslink_class(d)
        if d.get("link_type") == "constrains" and d.get("support") != "analogy" and d.get("label") != "ANALOGY-ONLY":
            assert klass == "constraint" and basis == "link_type: constrains", cid
        if d.get("link_type") == "causes":
            assert klass == "causal", cid
    assert c["crosslinks_by_claim_class"]["constraint"] == n_constrains
    assert len(doc["constraint_crosslinks"]) == n_constrains
    assert {x["id"] for x in doc["constraint_crosslinks"]} == {
        k for k, d in xs.items() if d.get("link_type") == "constrains"
    }


def test_known_constrains_cards_are_counted():
    ids = {x["id"] for x in _map()["constraint_crosslinks"]}
    assert {"x.physics.dormant-stellar-black-holes", "x.physics.gwb-astrometric-channel"} <= ids
    history = {i for i in ids if i.startswith("x.hist.")}
    assert len(history) >= 7
    # Tiwanaku stays `causes`: its yes card asserts the cause.
    assert "x.hist.tiwanaku-drought" not in ids
    assert crosslink_class(_typed_crosslinks()["x.hist.tiwanaku-drought"])[0] == "causal"


def test_no_causal_edge_comes_from_a_constrains_crosslink():
    doc = _map()
    constraint_ids = {x["id"] for x in doc["constraint_crosslinks"]}
    hubs = 0
    for edge in doc["edges"]:
        touching = {edge["source"], edge["target"]} & constraint_ids
        if touching and edge["relation"] in ("xl-field-a", "xl-field-b"):
            assert edge["class"] == "constraint", edge["id"]
            hubs += 1
    assert hubs == 2 * len(constraint_ids)


def test_causal_and_constraint_counts_add_up():
    c = _map()["counts"]
    ebc = c["edges_by_class"]
    assert sum(ebc.values()) == c["edges"]
    assert c["causal_hub_edges"] + c["causal_record_edges"] == ebc["causal"]
    assert c["constraint_hub_edges"] + c["constraint_record_edges"] == ebc["constraint"]
    assert c["constraint_hub_edges"] == 2 * c["crosslinks_by_claim_class"]["constraint"]
    assert c["causal_hub_edges"] == 2 * c["crosslinks_by_claim_class"]["causal"]
    # constrains lives only in the constraint class: dial limits plus constrains crosslinks.
    assert c["constraint_record_edges"] == c["edges_by_relation"]["dial-constrains"]


def test_typed_links_are_counted_apart_from_edges():
    c = _map()["counts"]
    t = c["typed_links"]
    assert t["causal"]["crosslinks"] == c["crosslinks_by_claim_class"]["causal"]
    assert t["constraint"]["crosslinks"] == c["crosslinks_by_claim_class"]["constraint"]
    assert t["causal"]["atlas_links"] == c["nodes_by_kind"]["atlas-link"]
    assert t["causal"]["stage_requires"] == c["edges_by_relation"]["stage-requires"]
    assert t["causal"]["total"] == t["causal"]["atlas_links"] + t["causal"]["stage_requires"] + t["causal"]["crosslinks"]
    assert t["distinct_records"] == (t["causal"]["total"] + t["constraint"]["crosslinks"])
    # Typed links are fewer than the edges they produce.
    assert t["distinct_records"] < c["edges_by_class"]["causal"] + c["edges_by_class"]["constraint"]


def test_gaps_list_is_generated_and_adds_nothing():
    doc = _map()
    text = gaps_markdown(doc)
    assert text == gaps_markdown(doc)
    for orphan in doc["coverage"]["orphans"]:
        assert f"`{orphan['id']}`" in text
    assert f"({len(doc['coverage']['orphans'])} nodes with no relation in any file)" in text
    assert "chain ×" not in text and "× chain" not in text
    assert "Holes in the full map" in text


def test_fullmap_js_knows_the_constraint_class():
    js = (REPO / "site" / "static" / "fullmap.js").read_text(encoding="utf-8")
    assert '"constraint"' in js and "typed_links" in js and "distinct typed links" in js


def test_mathematical_is_its_own_class_with_the_locked_precedence():
    assert "mathematical" in CLASSES
    base = {"claim": "pattern", "label": "CONJECTURE"}
    # analogy always wins, even over a mathematical link_type
    assert crosslink_class({**base, "support": "analogy", "link_type": "same-mathematics"})[0] == "thematic"
    assert crosslink_class({**base, "support": "mathematics", "label": "ANALOGY-ONLY"})[0] == "thematic"
    # constrains and causes keep their classes
    assert crosslink_class({**base, "support": "mathematics", "link_type": "constrains"})[0] == "constraint"
    assert crosslink_class({**base, "support": "mechanism", "link_type": "causes"})[0] == "causal"
    # entails and same-mathematics are mathematical
    assert crosslink_class({**base, "support": "mathematics", "link_type": "entails"}) == ("mathematical", "link_type: entails")
    assert crosslink_class({**base, "support": "mathematics", "link_type": "same-mathematics"}) == ("mathematical", "link_type: same-mathematics")
    # untyped + support mathematics stays thematic (or causal if claim: cause); only a typed link is mathematical
    assert crosslink_class({**base, "support": "mathematics"})[0] == "thematic"
    assert crosslink_class({**base, "support": "mathematics", "claim": "cause"})[0] == "causal"
    assert crosslink_class({**base, "support": "mechanism"})[0] == "thematic"
    assert crosslink_class({**base, "support": "mathematics", "link_type": "co-occurs"})[0] == "thematic"


def test_every_mathematical_crosslink_is_counted_and_no_other_is():
    doc = _map()
    xs = _typed_crosslinks()
    expected = {cid for cid, d in xs.items() if crosslink_class(d)[0] == "mathematical"}
    nodes = {n["id"] for n in doc["nodes"] if n["kind"] == "crosslink" and n["claim_class"] == "mathematical"}
    assert nodes == expected
    c = doc["counts"]
    assert c["typed_links"]["mathematical"]["crosslinks"] == len(expected)
    assert c["crosslinks_by_claim_class"].get("mathematical", 0) == len(expected)
    assert c["mathematical_hub_edges"] == 2 * len(expected)
    assert c["mathematical_hub_edges"] + c["mathematical_record_edges"] == c["edges_by_class"]["mathematical"]
    for n in doc["nodes"]:
        if n["kind"] == "crosslink" and n["id"] in expected:
            assert n["claim_class_basis"] in ("link_type: entails", "link_type: same-mathematics")


def test_fullmap_js_and_html_know_the_mathematical_class():
    js = (REPO / "site" / "static" / "fullmap.js").read_text(encoding="utf-8")
    html = (REPO / "site" / "templates" / "fullmap.html").read_text(encoding="utf-8")
    assert '"mathematical"' in js and "mathematical:" in js and "mathematical_hub_edges" in js
    assert "mathematical edge" in html


def test_lineage_edges_come_from_the_lineage_field():
    doc = _map()
    lineage = [e for e in doc["edges"] if e["class"] == "lineage"]
    assert lineage, "attempt lineage should appear on the map"
    for edge in lineage:
        assert edge["relation"] in {
            "lineage-descends-from", "lineage-reduces-to", "lineage-killed-by", "lineage-shares-prediction"
        }
        assert edge["label"] in {"cited", "standard", "guess"}
        assert all(src["field"] == "lineage" for src in edge["sources"])
