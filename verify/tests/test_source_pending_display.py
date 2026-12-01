"""Unverified sources display as 'source pending', not as a fake citation."""

from __future__ import annotations

import json
import sys
from pathlib import Path

REPO = Path(__file__).resolve().parents[2]
SITE = REPO / "site"
if str(SITE) not in sys.path:
    sys.path.insert(0, str(SITE))

from source_display import (  # noqa: E402
    PENDING_LABEL,
    format_source_label,
    format_source_labels,
    load_source_catalog,
)


def test_format_source_label_pending_placeholder():
    record = {
        "id": "pending-priest-design",
        "title": "Source pending (design card awaiting draft)",
        "authors": [],
        "verified": False,
    }
    assert format_source_label(record, "pending-priest-design") == PENDING_LABEL


def test_format_source_label_unverified_keeps_title():
    record = {
        "id": "archive-depth-v1-lock-ebd5d74",
        "title": "archive-depth v1 LOCK (ebd5d74; before any code or scored run)",
        "authors": ["Physicist"],
        "year": 2026,
        "verified": False,
    }
    label = format_source_label(record, record["id"])
    assert label.startswith(PENDING_LABEL + ": ")
    assert "archive-depth v1 LOCK" in label
    assert "Physicist" not in label
    assert "2026" not in label


def test_format_source_label_verified_keeps_id():
    record = {
        "id": "mcgrew2001",
        "title": "Probabilities and the Fine-Tuning Argument: a Sceptical View",
        "verified": True,
        "year": 2001,
    }
    assert format_source_label(record, "mcgrew2001") == "mcgrew2001"
    assert format_source_label(None, "unknown-id") == "unknown-id"


def test_pending_priest_design_record_is_not_a_fake_citation():
    sources = json.loads((REPO / "sources" / "sources.json").read_text(encoding="utf-8"))
    record = next(item for item in sources if item["id"] == "pending-priest-design")
    assert record["title"] == "Source pending (design card awaiting draft)"
    assert record.get("authors") == []
    assert "year" not in record
    assert "identifier" not in record
    assert record["verified"] is False
    catalog = load_source_catalog(REPO)
    labels = format_source_labels(["pending-priest-design", "mcgrew2001"], catalog)
    assert labels[0] == PENDING_LABEL
    assert labels[1] == "mcgrew2001"


def test_site_index_marks_unverified_sources_as_pending(tmp_path, monkeypatch):
    """The built index carries sources_display, and the design card is 'source pending'."""
    import json as jsonlib
    import subprocess
    import sys as syslib

    out = tmp_path / "site"
    subprocess.check_call(
        [syslib.executable, "site/build.py", "--out", str(out), "--cname", "toeatlas.si"],
        cwd=REPO,
    )
    index = jsonlib.loads((out / "data" / "index.json").read_text(encoding="utf-8"))
    design = next(item for item in index["crosslinks"] if item["id"] == "x.attempt.design")
    assert design["sources"] == ["pending-priest-design"]
    assert design["sources_display"] == [PENDING_LABEL]
    assert "Priest" not in " ".join(design["sources_display"])
    assert "2026" not in " ".join(design["sources_display"])
    app = (out / "app.js").read_text(encoding="utf-8")
    shell = (out / "atlas-shell.js").read_text(encoding="utf-8")
    assert "sources_display" in app
    assert "sources_display" in shell
