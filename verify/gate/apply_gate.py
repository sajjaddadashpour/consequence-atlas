"""Write signed attestations into their cards (CI only, after sign_report).

    python3 -m verify.gate.apply_gate attestations.json

For each attestation whose signature verifies against the committed public key, sets the card's
label to the signed label, label_set_by to "verify", and gate to the signed block. Cards are
rewritten in their existing format (2-space JSON). Prints the card ids it changed.
"""
from __future__ import annotations

import json
import sys
from pathlib import Path

from . import attest
from .sign_report import find_card


def apply(atts: list[dict], keys_dir: Path = attest.KEYS_DIR, finder=find_card) -> list[str]:
    changed = []
    for att in atts:
        p = finder(att["payload"]["card_id"])
        if p is None:
            continue
        text = p.read_text(encoding="utf-8")
        card = json.loads(text)
        new = dict(card)
        new["label"] = att["payload"]["label"]
        new["label_set_by"] = "verify"
        new["gate"] = attest.gate_block(att)
        errs = attest.verify_gate_block(new, keys_dir, p.parent)
        if errs:
            print(f"skip {card.get('id')}: {'; '.join(errs)}", file=sys.stderr)
            continue
        ascii_only = json.dumps(card, indent=2, ensure_ascii=True) in (text, text.rstrip("\n"))
        out = json.dumps(new, indent=2, ensure_ascii=ascii_only)
        p.write_text(out + ("\n" if text.endswith("\n") else ""), encoding="utf-8")
        changed.append(card["id"])
    return changed


def main(argv: list[str] | None = None) -> int:
    args = argv if argv is not None else sys.argv[1:]
    atts = json.loads(Path(args[0]).read_text())
    for cid in apply(atts):
        print(cid)
    return 0


if __name__ == "__main__":
    sys.exit(main())
