"""One-time migration: write atlas/questions/<q-id>.yaml for rival sets whose question card
states its question plainly.

    python3 -m verify.migrate_questions          # write the files that do not exist yet
    python3 -m verify.migrate_questions --check  # exit 1 if a listed file is missing (files are hand-owned after migration)

Scope (team decision, 2026-12-10): the 20 rival sets of the physics attempts register, whose
question cards read "Open question (attempts register group '...'): <question>". The other rival
sets (history, chemistry, religion, philosophy, biology, and physics sets outside the register)
open with evidence rather than a question, so their field seats write those question files by
hand. verify warns about every rival set that has no question file yet.

The question card itself is kept unchanged; the question file names it as `card` (alias).
`asks` is set by hand below, one line per question, for review.
"""

from __future__ import annotations

import argparse
import sys
from io import StringIO
from pathlib import Path

from ruamel.yaml import YAML

REPO = Path(__file__).resolve().parents[1]

# rival_set -> asks. Judgement calls are marked; reviewers may change any of them.
ASKS: dict[str, str] = {
    "q.physics.anomalies-new-physics": "whether",
    "q.physics.baryon-asymmetry": "why",
    "q.physics.bh-information": "whether",
    "q.physics.classical-gravity-unification": "what",
    "q.physics.cosmic-origin": "why",
    "q.physics.dark-matter-composition": "what",
    "q.physics.fine-tuning": "why",
    "q.physics.gauge-unification": "whether",
    "q.physics.gravity-emergence": "whether",
    "q.physics.hierarchy": "why",
    "q.physics.hubble-tension": "what",  # "What causes ...": identifies a cause
    "q.physics.initial-conditions": "why",  # origin / initial conditions
    "q.physics.is-gravity-quantum": "whether",
    "q.physics.missing-mass": "what",  # "Is it A, B or C": a choice among candidates
    "q.physics.neutrino-mass-origin": "how",  # "Where do masses come from": a mechanism
    "q.physics.qg-fingerprint": "whether",
    "q.physics.quantum-gravity-uv": "what",
    "q.physics.quantum-measurement": "how",  # "What, physically, happens": a process
    "q.physics.strong-cp": "why",
    "q.physics.unified-theory": "what",
}

PREFIX = "Open question (attempts register"


def _yaml() -> YAML:
    y = YAML()
    y.default_flow_style = False
    y.width = 4096
    return y


def load_crosslinks(root: Path) -> list[dict]:
    loader = YAML(typ="safe")
    out = []
    for path in sorted((root / "atlas" / "crosslinks").glob("*.yaml")):
        data = loader.load(path.read_text(encoding="utf-8"))
        if isinstance(data, dict):
            out.append(data)
    return out


def statement_from(card: dict) -> str:
    pattern = str((card.get("a") or {}).get("pattern") or "")
    if not pattern.startswith(PREFIX) or "): " not in pattern:
        raise ValueError(f"{card.get('id')}: question card does not start with {PREFIX!r}")
    return pattern.split("): ", 1)[1].strip()


def build(root: Path) -> dict[str, str]:
    """Return {relative path: YAML text} for every question in ASKS."""
    links = load_crosslinks(root)
    by_set: dict[str, list[dict]] = {}
    for d in links:
        if isinstance(d.get("rival_set"), str):
            by_set.setdefault(d["rival_set"], []).append(d)
    files: dict[str, str] = {}
    for qid, asks in sorted(ASKS.items()):
        members = by_set.get(qid) or []
        card = next((d for d in members if d.get("rival_role") == "question"), None)
        other = next((d for d in members if d.get("rival_role") == "other"), None)
        if card is None or other is None:
            raise ValueError(f"{qid}: rival set has no question card or no other card")
        fields = sorted({f for f in ((card.get("a") or {}).get("field"), (card.get("b") or {}).get("field")) if f})
        doc = {
            "id": qid,
            "asks": asks,
            "statement": statement_from(card),
            "fields": fields,
            "relation": card.get("relation"),
            "card": card["id"],
            "other": other["id"],
            "proposed_by": card.get("proposed_by") or "physicist",
            "notes": (
                "Migrated on 2026-12-10 from the question card named in `card`, which is kept as an alias. "
                "Status is computed by verify from the answers; this file carries no label."
            ),
        }
        buf = StringIO()
        _yaml().dump(doc, buf)
        files[f"atlas/questions/{qid}.yaml"] = buf.getvalue()
    return files


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--check", action="store_true", help="fail if a listed question file is missing")
    ap.add_argument("--root", type=Path, default=REPO)
    args = ap.parse_args(argv)
    files = build(args.root)
    bad = 0
    for rel, text in files.items():
        path = args.root / rel
        if args.check:
            if not path.is_file():
                print(f"missing: {rel}")
                bad += 1
            continue
        if path.exists():
            continue  # hand-owned after migration; never overwrite
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(text, encoding="utf-8")
        print(f"wrote {rel}")
    return 1 if bad else 0


if __name__ == "__main__":
    sys.exit(main())
