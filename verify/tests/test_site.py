"""The static site builds, and dial records are copied rather than rewritten."""

from __future__ import annotations

import json
import shutil
import subprocess
import sys
from pathlib import Path

import pytest
from ruamel.yaml import YAML

REPO = Path(__file__).resolve().parents[2]


def test_site_build_copies_dials_and_pages(tmp_path: Path):
    out = tmp_path / "site"
    subprocess.check_call(
        [sys.executable, "site/build.py", "--out", str(out), "--cname", "toeatlas.si"],
        cwd=REPO,
    )
    index = json.loads((out / "data" / "index.json").read_text(encoding="utf-8"))
    assert index["format_version"] == "0.2.0"
    loader = YAML(typ="safe")
    seen = set()
    for path in sorted((REPO / "dials").glob("*.yaml")):
        data = loader.load(path.read_text(encoding="utf-8"))
        match = next(item for item in index["dials"] if item["id"] == data["id"])
        assert match["ours"] == data["ours"]
        assert list(match["range"]) == list(data["range"])
        assert match["name"] == data["name"]
        seen.add(data["id"])
    assert seen == {
        "alpha",
        "beta",
        "strong",
        "cosmological-constant",
        "dimensions",
        "arrow",
        # open dials (no atlas link yet), added by the 2026-12-15 causal-chain pass
        "baryon-asymmetry",
        "fluctuation-amplitude",
        "spatial-curvature",
        "strong-cp-angle",
        "weak-scale",
        "neutrino-mass",
        # open dial added 2026-12-16 for the Hubble-tension programs
        "hubble-rate",
    }
    html = (out / "lab.html").read_text(encoding="utf-8")
    registry = (out / "registry.html").read_text(encoding="utf-8")
    assert "playground.js" in html
    assert 'id="browse"' in registry
    assert (out / "llms.txt").is_file()
    assert (out / "CNAME").read_text(encoding="utf-8").strip() == "toeatlas.si"
    manifest = json.loads((out / "models" / "manifest.json").read_text(encoding="utf-8"))
    assert [item["id"] for item in manifest] == ["atlas", "starter"]
    assert (out / "engine" / "atlas.js").is_file()
    assert (out / "engine" / "starter.js").is_file()
    for path in (REPO / "site").rglob("*"):
        if "engine" in path.parts:
            continue
        if path.suffix.lower() not in {".js", ".html", ".css"}:
            continue
        assert "mirror ratio" not in path.read_text(encoding="utf-8").lower()


def test_site_shows_card_file_labels_only(tmp_path: Path):
    out = tmp_path / "site"
    subprocess.check_call(
        [sys.executable, "site/build.py", "--out", str(out), "--cname", "toeatlas.si"],
        cwd=REPO,
    )
    index = json.loads((out / "data" / "index.json").read_text(encoding="utf-8"))
    by_id = {card["id"]: card for card in index["cards"]}
    for bucket in ("cards", "dead-ends"):
        for path in (REPO / bucket).rglob("card.json"):
            data = json.loads(path.read_text(encoding="utf-8"))
            listed = by_id[data["id"]]
            assert listed["label"] == data["label"]
            assert "gate_label" not in listed
    assert by_id["c.v3o.011.kibble-quench.sf-noise"]["label"] == "CONJECTURE"
    assert by_id["c.v3o.011.kibble-quench.sf-temp"]["label"] == "CONJECTURE"
    phrase = "unsigned prototype check, not a label"
    assert phrase in (out / "app.js").read_text(encoding="utf-8")
    assert phrase in (out / "playground.js").read_text(encoding="utf-8")
    assert phrase in (out / "registry.html").read_text(encoding="utf-8")


def test_exact_typed_value_round_trips_through_the_url():
    node = shutil.which("node")
    if not node:
        pytest.skip("node is not installed")
    subprocess.check_call([node, "site/check-exact.mjs"], cwd=REPO)
    source = (REPO / "site" / "static" / "playground.js").read_text(encoding="utf-8")
    assert "commitExact" in source
    assert "pg-exact" in source


def test_model_contract():
    node = shutil.which("node")
    if not node:
        pytest.skip("node is not installed")
    subprocess.check_call([node, "site/check-models.mjs"], cwd=REPO)
    subprocess.check_call([node, "site/check-runs.mjs"], cwd=REPO)


def test_front_door_for_humans(tmp_path: Path):
    out = tmp_path / "site"
    subprocess.check_call(
        [sys.executable, "site/build.py", "--out", str(out), "--cname", "toeatlas.si"],
        cwd=REPO,
    )
    html = (out / "index.html").read_text(encoding="utf-8")
    assert "{{" not in html
    assert "not externally human-refereed" in html
    assert 'href="lab.html"' in html and 'href="fullmap.html"' in html and 'href="graph.html"' in html
    assert "data-family-strip" in html
    assert 'class="axis axis-provenance"' in html and 'class="axis axis-strength"' in html
    index = json.loads((out / "data" / "index.json").read_text(encoding="utf-8"))
    for stage in index["stages"]:
        assert stage["id"] in html
    assert 'location.replace("lab.html"' in html  # old shared playground links still open
    css = (out / "site.css").read_text(encoding="utf-8")
    assert "--mono" in css and "prefers-color-scheme: dark" in css
    assert 'href="site.css' in html and 'href="home.css' in html
    assert "fonts.googleapis.com" not in html


def test_front_page_carries_honesty_chrome_and_does_not_rewrite_labels(tmp_path: Path):
    out = tmp_path / "site"
    subprocess.check_call(
        [sys.executable, "site/build.py", "--out", str(out), "--cname", "toeatlas.si"],
        cwd=REPO,
    )
    html = (out / "lab.html").read_text(encoding="utf-8")
    assert "Possible universes" in html
    assert 'id="spine"' in html
    assert "Locked evaluation, not a prediction" in html
    assert "Live · not a promotion" in html
    assert "Reading the atlas" in html
    assert "<details id=\"first-legend\"" in html or "<details id='first-legend'" in html or 'id="first-legend"' in html
    shell = (out / "atlas-shell.js").read_text(encoding="utf-8")
    assert "dominantLabel" in shell
    assert "toeatlas.legend.dismissed.v1" in shell
    play = (out / "playground.js").read_text(encoding="utf-8")
    assert "No experiment card is attached" in play
    assert "The picture does not change it" in play
    css = (out / "styles.css").read_text(encoding="utf-8")
    assert "--status-pass" in css
    assert "--ours-ring" in css
    # The compact index still carries only file labels.
    index = json.loads((out / "data" / "index.json").read_text(encoding="utf-8"))
    by_id = {card["id"]: card for card in index["cards"]}
    for bucket in ("cards", "dead-ends"):
        for path in (REPO / bucket).rglob("card.json"):
            data = json.loads(path.read_text(encoding="utf-8"))
            assert by_id[data["id"]]["label"] == data["label"]



def _file_counts(root: Path) -> dict:
    cards = list((root / "cards").rglob("card.json"))
    dead_ends = list((root / "dead-ends").rglob("card.json"))
    links = list((root / "atlas" / "links").glob("*.yaml"))
    crosslinks = list((root / "atlas" / "crosslinks").glob("*.yaml"))
    return {
        "cards": len(cards),
        "dead_ends": len(dead_ends),
        "cards_and_dead_ends": len(cards) + len(dead_ends),
        "links": len(links),
        "crosslinks": len(crosslinks),
    }


def test_registry_counts_track_repository_files(tmp_path: Path):
    """Hero totals and index.json must be generated from the repo, not frozen text."""
    template = (REPO / "site" / "templates" / "registry.html").read_text(encoding="utf-8")
    assert "The 98 CONJECTURE cards" not in template
    assert "{{N_CROSSLINKS}}" in template
    assert "{{N_TOTAL_CARDS}}" in template

    expected = _file_counts(REPO)
    out = tmp_path / "site"
    subprocess.check_call(
        [sys.executable, "site/build.py", "--out", str(out), "--cname", "toeatlas.si"],
        cwd=REPO,
    )
    index = json.loads((out / "data" / "index.json").read_text(encoding="utf-8"))
    counts = index["counts"]
    for key, n in expected.items():
        assert counts[key] == n, f"{key}: index has {counts[key]}, repo has {n}"

    loader = YAML(typ="safe")
    by_id = {item["id"]: item for item in index.get("crosslinks") or []}
    assert len(by_id) == expected["crosslinks"]
    for path in sorted((REPO / "atlas" / "crosslinks").glob("*.yaml")):
        data = loader.load(path.read_text(encoding="utf-8")) or {}
        listed = by_id[data["id"]]
        assert listed["label"] == data["label"]
        assert listed["kind"] == "crosslink"

    registry = (out / "registry.html").read_text(encoding="utf-8")
    assert "{{" not in registry
    assert "The 98 CONJECTURE cards" not in registry
    assert f"<strong>{expected['cards_and_dead_ends']}</strong> experiment cards" in registry
    assert f"<strong>{expected['links']}</strong> atlas links" in registry
    assert f"<strong>{expected['crosslinks']}</strong> cross-field links" in registry
    conjecture = counts["card_labels"].get("CONJECTURE", 0)
    reproduced = counts["card_labels"].get("REPRODUCED", 0)
    assert f"{conjecture} cards are labelled CONJECTURE" in registry
    assert f"{reproduced} are labelled REPRODUCED" in registry
    assert "x.hist.gibrat-explains-zipf" in json.dumps(index["crosslinks"])
    app = (out / "app.js").read_text(encoding="utf-8")
    assert "index.crosslinks" in app


def test_front_page_metro_dots_and_check_panel(tmp_path: Path):
    """The front page redraws the records: one dot per attempt program (rivals round, the rest square), every stage
    and dial on the metro, every station's links taken from atlas/links, and a tappable zero that tells outside
    experts how to check."""
    import csv

    out = tmp_path / "site"
    subprocess.check_call([sys.executable, "site/build.py", "--out", str(out)], cwd=REPO)
    html = (out / "index.html").read_text(encoding="utf-8")
    front = json.loads((out / "data" / "front.json").read_text(encoding="utf-8"))
    index = json.loads((out / "data" / "index.json").read_text(encoding="utf-8"))
    with (REPO / "atlas" / "attempts" / "register.csv").open(encoding="utf-8") as fh:
        rivals = [row["card_id"] for row in csv.DictReader(fh) if row["role"] == "rival"]
    programs = sorted(p.stem for p in (REPO / "atlas" / "attempts" / "programs").glob("*.yaml"))
    assert html.count('class="dot ') == len(programs) + 5  # one per attempt, plus five in the key
    for cid in rivals:
        assert f'data-id="{cid}"' in html and cid in front["cards"]
        assert f'class="dot {front["cards"][cid]["v"]}" data-id="{cid}"' in html  # rivals are the round dots
    assert html.count(" nr\" data-id=") == len(programs) - len(rivals)
    # Every attempt is tied in somewhere: a question it answers, a chain step, another attempt, or a linked claim.
    loose = [k for k, c in front["cards"].items() if not (c["qs"] or c["ex"] or c["tie"] or c["cx"])]
    assert not loose, loose
    for stage in index["stages"]:
        assert f'data-id="{stage["id"]}"' in html
        assert len(front["stations"][stage["id"]]["links"]) == sum(1 for l in index["links"] if l["to"] == stage["id"])
    for dial in index["dials"]:
        assert f'data-id="{dial["id"]}"' in html
    assert 'id="check-open"' in html and 'id="check"' in html and "/issues/new" in html
    assert (out / "front.js").exists()
    # Every attempt shown has plain text, from its own block or its x.attempt card.
    assert all(card["plain"] for card in front["cards"].values())
