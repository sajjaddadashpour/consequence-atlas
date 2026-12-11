"""Source display follows kind: placeholder, internal-record, bibliographic."""

from __future__ import annotations

import json
import sys
from pathlib import Path

REPO = Path(__file__).resolve().parents[2]
SITE = REPO / "site"
if str(SITE) not in sys.path:
    sys.path.insert(0, str(SITE))

from source_display import (  # noqa: E402
    INTERNAL_LABEL,
    PENDING_LABEL,
    format_source_label,
    format_source_labels,
    load_source_catalog,
    source_kind,
)


def test_format_source_label_pending_placeholder():
    record = {
        "id": "pending-priest-design",
        "title": "Source pending (design card awaiting draft)",
        "authors": [],
        "kind": "placeholder",
        "verified": False,
    }
    assert format_source_label(record, "pending-priest-design") == PENDING_LABEL
    assert source_kind(record) == "placeholder"


def test_format_source_label_internal_record_is_not_pending():
    record = {
        "id": "archive-depth-v1-lock-ebd5d74",
        "title": "archive-depth v1 LOCK (ebd5d74; before any code or scored run)",
        "authors": ["Physicist"],
        "year": 2026,
        "kind": "internal-record",
        "verified": False,
    }
    label = format_source_label(record, record["id"])
    assert label.startswith(INTERNAL_LABEL + ": ")
    assert "archive-depth v1 LOCK" in label
    assert "recorded by Physicist" in label
    assert PENDING_LABEL not in label
    # authors are shown as recorders, not as a "Physicist (2026)" citation
    assert "Physicist (2026)" not in label
    assert not label.endswith("(2026)")


def test_format_source_label_verified_bibliographic_keeps_id():
    record = {
        "id": "mcgrew2001",
        "title": "Probabilities and the Fine-Tuning Argument: a Sceptical View",
        "verified": True,
        "year": 2001,
    }
    assert source_kind(record) == "bibliographic"
    assert format_source_label(record, "mcgrew2001") == "mcgrew2001"
    assert format_source_label(None, "unknown-id") == "unknown-id"


def test_pending_priest_design_record_is_a_placeholder():
    sources = json.loads((REPO / "sources" / "sources.json").read_text(encoding="utf-8"))
    record = next(item for item in sources if item["id"] == "pending-priest-design")
    assert record["title"] == "Source pending (design card awaiting draft)"
    assert record.get("authors") == []
    assert "year" not in record
    assert "identifier" not in record
    assert record["kind"] == "placeholder"
    assert record["verified"] is False
    catalog = load_source_catalog(REPO)
    labels = format_source_labels(["pending-priest-design", "mcgrew2001"], catalog)
    assert labels[0] == PENDING_LABEL
    assert labels[1] == "mcgrew2001"


def test_forge_notes_are_internal_records():
    sources = json.loads((REPO / "sources" / "sources.json").read_text(encoding="utf-8"))
    forge = [item for item in sources if item.get("kind") == "internal-record"]
    assert len(forge) == 28
    catalog = load_source_catalog(REPO)
    for record in forge:
        assert record.get("authors") == ["Physicist"]
        assert record["verified"] is False
        label = format_source_label(catalog[record["id"]], record["id"])
        assert label.startswith(INTERNAL_LABEL + ": ")
        assert record["title"] in label
        assert "recorded by Physicist" in label
        assert PENDING_LABEL not in label


def test_site_index_uses_kind_for_source_display(tmp_path):
    """The built index shows the design placeholder as pending and forge notes as internal records."""
    import subprocess
    import sys as syslib

    out = tmp_path / "site"
    subprocess.check_call(
        [syslib.executable, "site/build.py", "--out", str(out), "--cname", "toeatlas.si"],
        cwd=REPO,
    )
    index = json.loads((out / "data" / "index.json").read_text(encoding="utf-8"))
    design = next(item for item in index["crosslinks"] if item["id"] == "x.attempt.design")
    assert design["sources"] == ["pending-priest-design"]
    assert design["sources_display"] == [PENDING_LABEL]
    assert "Priest" not in " ".join(design["sources_display"])
    assert "2026" not in " ".join(design["sources_display"])

    hist = next(
        item for item in index["crosslinks"] if item["id"] == "x.hist.time-order-birth-records"
    )
    assert hist["sources_display"]
    for label in hist["sources_display"]:
        assert label.startswith(INTERNAL_LABEL + ": ")
        assert PENDING_LABEL not in label
        assert "recorded by Physicist" in label

    app = (out / "app.js").read_text(encoding="utf-8")
    shell = (out / "atlas-shell.js").read_text(encoding="utf-8")
    assert "sources_display" in app
    assert "sources_display" in shell
