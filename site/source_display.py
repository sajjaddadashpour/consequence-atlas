"""How source records are shown on the site.

Display follows the optional ``kind`` field (default ``bibliographic``):

- ``placeholder`` is shown as ``source pending``.
- ``internal-record`` is an in-repo lock or results note, shown as
  ``internal forge record (not peer-reviewed): <title>``. Recorders are
  kept on the record and shown as such, not as a bibliographic citation.
- ``bibliographic`` (the default) is shown by source id, as before.
"""

from __future__ import annotations

import json
from pathlib import Path

PENDING_LABEL = "source pending"
INTERNAL_LABEL = "internal forge record (not peer-reviewed)"


def source_kind(record: dict | None) -> str:
    if not isinstance(record, dict):
        return "bibliographic"
    kind = record.get("kind") or "bibliographic"
    return kind if kind in {"bibliographic", "internal-record", "placeholder"} else "bibliographic"


def format_source_label(record: dict | None, source_id: str) -> str:
    """Return the visible label for one cited source id."""
    kind = source_kind(record)
    if kind == "placeholder":
        return PENDING_LABEL
    if kind == "internal-record":
        title = (record or {}).get("title") or source_id
        authors = [name for name in ((record or {}).get("authors") or []) if name]
        label = f"{INTERNAL_LABEL}: {title}"
        if authors:
            label += f" (recorded by {', '.join(authors)})"
        return label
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
