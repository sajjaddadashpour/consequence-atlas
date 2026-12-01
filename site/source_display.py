"""How unverified source records are shown on the site.

A ``verified: false`` record is displayed as ``source pending``, not as a
bibliographic citation. If the record has a title that is not already a
pending notice, the title is kept after the label so the reader can still
see which document was cited (for example an in-repo lock file).
"""

from __future__ import annotations

import json
from pathlib import Path

PENDING_LABEL = "source pending"


def format_source_label(record: dict | None, source_id: str) -> str:
    """Return the visible label for one cited source id."""
    if isinstance(record, dict) and record.get("verified") is False:
        title = record.get("title") or ""
        if title and not str(title).lower().startswith(PENDING_LABEL):
            return f"{PENDING_LABEL}: {title}"
        return PENDING_LABEL
    return source_id


def format_source_labels(source_ids: list, catalog: dict) -> list[str]:
    labels: list[str] = []
    for item in source_ids:
        if not isinstance(item, str):
            continue
        labels.append(format_source_label(catalog.get(item), item))
    return labels


def load_source_catalog(root: Path) -> dict[str, dict]:
    """Load every source record under sources/ (sources.json and the register)."""
    catalog: dict[str, dict] = {}
    folder = root / "sources"
    if not folder.is_dir():
        return catalog
    for path in sorted(folder.glob("*.json")):
        data = json.loads(path.read_text(encoding="utf-8"))
        if not isinstance(data, list):
            continue
        for record in data:
            if isinstance(record, dict) and isinstance(record.get("id"), str):
                catalog[record["id"]] = record
    return catalog
