"""The "Build a universe" page (lab.html): its data is generated from the repo, labels are copied as
they are, and a constant dial path gives exactly the locked engine's evaluate()."""

from __future__ import annotations

import json
import shutil
import subprocess
import sys
from pathlib import Path

import pytest
from ruamel.yaml import YAML

REPO = Path(__file__).resolve().parents[2]


@pytest.fixture(scope="module")
def site(tmp_path_factory) -> Path:
    out = tmp_path_factory.mktemp("builder") / "site"
    subprocess.check_call([sys.executable, "site/build.py", "--out", str(out)], cwd=REPO)
    return out


def _load(path: Path):
    return YAML(typ="safe").load(path.read_text(encoding="utf-8")) or {}


def test_builder_json_is_generated_from_the_files(site: Path):
    data = json.loads((site / "data" / "builder.json").read_text(encoding="utf-8"))
    assert data["format"] == "consequence-atlas-builder"

    # Dials: the ten the checker turns, with their recorded ours value.
    assert [d["id"] for d in data["dials"]] == [
        "alpha", "beta", "strong", "cosmological_constant", "dimensions", "arrow",
        "weak_scale", "strong_cp_angle", "fluctuation_amplitude", "baryon_asymmetry",
    ]
    for d in data["dials"]:
        rec = _load(REPO / "dials" / f"{d['yaml']}.yaml")
        assert d["ours"] == rec["ours"]
        assert d["plain"] == rec["plain"]["summary"]

    # Eras hold every stage once, in time order, each era a run of consecutive steps.
    stages = sorted((_load(p) for p in (REPO / "atlas" / "stages").glob("*.yaml")), key=lambda s: s["order"])
    flat = [sid for era in data["eras"] for sid in era["stages"]]
    assert flat == [s["id"] for s in stages]
    assert len(data["eras"]) == 4

    # Limits and goals keep the label in their file; counts follow the files.
    limits, goals = {}, {}
    for path in (REPO / "bench" / "ledger").glob("*.yaml"):
        for c in _load(path).get("constraints") or []:
            if c.get("tier") == "hard" and c["id"].startswith("c."):
                limits[c["id"]] = c["label"]
            elif c["id"].startswith("t."):
                goals[c["id"]] = c["label"]
    tb = data["toolbox"]
    assert {c["id"]: c["label"] for c in tb["limits"]} == limits
    assert {c["id"]: c["label"] for c in tb["goals"]} == goals
    catalog = _load(REPO / "bench" / "ingredients" / "catalog.yaml")
    pieces = {i["id"]: i["basis"] for g in tb["pieces"] for i in g["items"]}
    assert pieces == {i["id"]: i["basis"] for i in catalog["ingredients"]}

    # Lean results name theorems that are in their files, and the link labels are the stored ones.
    link_labels = {_load(p)["id"]: _load(p)["label"] for p in (REPO / "atlas" / "links").glob("*.yaml")}
    assert any(r["id"] == "weakest-link" for r in tb["proved"])
    for r in tb["proved"]:
        for link in r["links"]:
            assert link["label"] == link_labels[link["id"]]
    for s in data["stages"]:
        for link in s["links"]:
            assert link["label"] == link_labels[link["id"]]


def test_build_a_universe_page(site: Path):
    html = (site / "lab.html").read_text(encoding="utf-8")
    assert "{{" not in html
    assert "<title>Build a universe" in html
    assert 'src="builder.js?v=' in html and 'href="builder.css?v=' in html
    assert "not a prediction" in html
    assert "Effects of the change itself are not modelled." in html
    assert "Reset to ours" in html and "Copy link" in html
    # The expert tools stay, collapsed, lower down.
    assert html.index('id="b-tools"') < html.index('id="more-tools"') < html.index('id="universe-map"')
    for page in ("index.html", "registry.html", "graph.html", "fullmap.html", "lab.html"):
        text = (site / page).read_text(encoding="utf-8")
        assert ">Build a universe</a>" in text and ">Other universes</a>" not in text, page
    template = (REPO / "site" / "templates" / "lab.html").read_text(encoding="utf-8")
    guided = template[template.index('<main id="top"'):template.index('id="more-tools"')]
    assert "—" not in guided
    builder = (REPO / "site" / "static" / "builder.js").read_text(encoding="utf-8")
    assert "—" not in builder
    assert "engine/atlas.js" in builder and "evaluatePath" in builder


def test_constant_path_equals_evaluate(site: Path):
    node = shutil.which("node")
    if not node:
        pytest.skip("node is not installed")
    subprocess.check_call([node, "site/check-builder.mjs", str(site / "data" / "builder.json")], cwd=REPO)
