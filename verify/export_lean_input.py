"""Export the records the Lean checker reads (lean/, `atlas-check`).

    python3 -m verify.export_lean_input OUT.json

One JSON object per record that has a string id: its kind, path, label, typed ``depends_on``,
legacy ``a.refs`` + ``b.refs``, ``rivals``, ``illustrates`` refs and the question fields. Only
types are normalised (non-string entries dropped); every rule is applied on the Lean side.
"""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

from verify.validate import repo_root, validate_root


def _strs(value: object) -> list[str]:
    return [v for v in value if isinstance(v, str)] if isinstance(value, list) else []


def export(root: Path) -> list[dict]:
    report = validate_root(root)
    out = []
    for d in report.documents:
        doc = d.document
        if not isinstance(doc, dict) or not isinstance(doc.get("id"), str):
            continue
        refs: list[str] = []
        for side in ("a", "b"):
            part = doc.get(side)
            if isinstance(part, dict):
                refs.extend(_strs(part.get("refs")))
        label = doc.get("label")
        rec = {
            "id": doc["id"],
            "kind": d.kind,
            "path": d.path,
            "label": label if isinstance(label, str) else None,
            "refs": refs,
            "rivals": _strs(doc.get("rivals")),
            "illustrates": [i["ref"] for i in doc.get("illustrates") or []
                            if isinstance(i, dict) and isinstance(i.get("ref"), str)],
            "rival_role": doc.get("rival_role") if isinstance(doc.get("rival_role"), str) else None,
            "rival_set": doc.get("rival_set"),
            "addresses": doc.get("addresses") if isinstance(doc.get("addresses"), str) else None,
        }
        if isinstance(doc.get("depends_on"), list):
            rec["depends_on"] = _strs(doc["depends_on"])
        if rec["rival_set"] is not None and not isinstance(rec["rival_set"], str):
            rec["rival_set"] = "<non-string>"
        out.append(rec)
    return out


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description="Export records for the Lean checker.")
    ap.add_argument("out", type=Path)
    ap.add_argument("--root", type=Path, default=repo_root())
    args = ap.parse_args(argv)
    records = export(args.root)
    args.out.write_text(json.dumps(records, ensure_ascii=False), encoding="utf-8")
    print(f"wrote {len(records)} records to {args.out}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
