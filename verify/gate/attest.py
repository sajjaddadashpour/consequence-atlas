"""Authoritative gate attestations: payloads, the card `gate` block and its verification.

A card's `gate` block is {checker, key_id, payload, signature}. It verifies only if:
  - key_id names a public key committed under verify/gate/keys/<key_id>.pub.pem and is not a local test key;
  - signature is Ed25519 over canonical(payload) with that key;
  - payload says authoritative=true, carries the same key_id, and matches the card's id, label,
    lock hash and engine hash;
  - payload's card_sha256 equals the hash of the card as it stands (without gate, label and
    label_set_by, which the promotion itself writes), and outputs_sha256 equals the hash of the card's
    committed outputs file. Editing anything else in the card or its outputs breaks the signature.
The private key never lives in the repository. See docs/proposals/GATE_SIGNING_KEY.md.
"""
from __future__ import annotations

import base64
import hashlib
import re
from pathlib import Path

from . import sign

ROOT = Path(__file__).resolve().parents[2]
KEYS_DIR = ROOT / "verify/gate/keys"
CHECKER = "verify/gate (consequence-atlas gate-sign workflow)"
KEY_ID_RE = re.compile(r"\Agate-[a-z0-9][a-z0-9-]{0,62}\Z")  # \Z: no trailing newline
RULES_DOC = ROOT / "docs/proposals/GATE_RERUN_RULES.md"
MIN_SEEDS = 5  # GATE_RERUN_RULES.md: at least 5 gate-assigned seeds per arm
PROMOTION_FIELDS = ("gate", "label", "label_set_by")  # written by the promotion, so outside card_sha256


def _sha(b: bytes) -> str:
    return "sha256:" + hashlib.sha256(b).hexdigest()


def card_sha256(card: dict) -> str:
    """Hash of the card without the fields a promotion writes."""
    return _sha(sign.canonical({k: v for k, v in card.items() if k not in PROMOTION_FIELDS}))


def outputs_file(card: dict) -> str | None:
    """The outputs file the card's runs point to (output_uri 'outputs.json#/arm/i'), if any."""
    for r in card.get("runs", []) or []:
        uri = r.get("output_uri", "") if isinstance(r, dict) else ""
        if "#/" in uri:
            return uri.split("#/")[0]
    return None


def outputs_sha256(card: dict, card_dir: Path | None) -> str | None:
    name = outputs_file(card)
    if not name or card_dir is None:
        return None
    p = (card_dir / name).resolve()
    if card_dir.resolve() not in p.parents or not p.is_file():
        return None
    return _sha(p.read_bytes())


def gate_code_sha256() -> str:
    """Hash of the gate checker's own code (verify/gate/*.py and run_arms.ts), for the record."""
    h = hashlib.sha256()
    d = ROOT / "verify/gate"
    for f in sorted([*d.glob("*.py"), d / "run_arms.ts"]):
        h.update(f.name.encode() + b"\0" + f.read_bytes() + b"\0")
    return "sha256:" + h.hexdigest()


def payload_for(result: dict, card: dict, engine_sha256: str, timestamp: str, runtime: str | None = None,
                card_dir: Path | None = None) -> dict:
    """Payload signed for one gate result (a CardResult as dict)."""
    from .gate import REPRO_REL_TOL
    r = result
    p = {"card_id": r["card_id"], "lock_hash": card["lock"]["hash"], "engine_sha256": engine_sha256, "label": r["label"],
         "result": {"measure": r["measure"], "full": r["full"], "half": r["half"], "null_full": r["null_full"], "null_half": r["null_half"],
                    "null_full_confirm": r["null_full_confirm"], "null_half_confirm": r["null_half_confirm"], "null_confirmed": r["null_confirmed"],
                    "q": r["q"], "repro": [r["repro_matched"], r["repro_checked"]], "repro_tolerance": r.get("repro_tolerance", 0), "status": r["status"]},
         "seeds": r["seeds"], "n_seeds": min((len(v) for v in r["seeds"].values()), default=0), "timestamp": timestamp,
         "card_sha256": card_sha256(card), "outputs_sha256": outputs_sha256(card, card_dir),
         "gate_code_sha256": gate_code_sha256(), "rules_sha256": _sha(RULES_DOC.read_bytes()) if RULES_DOC.is_file() else None,
         "repro_rel_tol": REPRO_REL_TOL, "repro_tolerance_fields": r.get("repro_tolerance_fields", []),
         "repro_max_rel_dev": r.get("repro_max_rel_dev", 0.0)}
    if runtime:
        p["runtime"] = runtime
    return p


def gate_block(att: dict, checker: str = CHECKER) -> dict:
    """The card `gate` field for a signed attestation {payload, signature}."""
    return {"checker": checker, "key_id": att["payload"]["key_id"], "payload": att["payload"], "signature": att["signature"]}


def verify_gate_block(card: dict, keys_dir: Path = KEYS_DIR, card_dir: Path | None = None) -> list[str]:
    """Problems with the card's gate block; [] means it verifies. With card_dir, the outputs file is checked too."""
    g = card.get("gate")
    if not isinstance(g, dict):
        return ["no gate block"]
    errs: list[str] = []
    key_id, payload, sig = g.get("key_id"), g.get("payload"), g.get("signature")
    if not isinstance(g.get("checker"), str) or not g["checker"].strip():
        errs.append("gate.checker is blank")
    if not isinstance(key_id, str) or not KEY_ID_RE.match(key_id):
        return errs + ["gate.key_id must look like 'gate-<name>' (local test keys never promote)"]
    if not isinstance(payload, dict) or not isinstance(sig, str):
        return errs + ["gate.payload and gate.signature are required"]
    pub_path = keys_dir / f"{key_id}.pub.pem"
    if any(p.is_symlink() for p in (pub_path, keys_dir, keys_dir.parent, keys_dir.parent.parent)):
        return errs + ["the public key or its verify/gate/keys directory is a symlink; keys must be plain files"]
    if not pub_path.is_file():
        return errs + [f"no public key verify/gate/keys/{key_id}.pub.pem in the repository"]
    try:
        base64.b64decode(sig, validate=True)
        pub = sign.load_public(pub_path.read_bytes())
    except (ValueError, TypeError):
        return errs + ["gate.signature or the public key is malformed"]
    if not sign.verify({"payload": payload, "signature": sig}, pub):
        return errs + ["gate.signature does not verify against the published key"]
    want = {"key_id": key_id, "authoritative": True, "card_id": card.get("id"), "label": card.get("label"),
            "lock_hash": (card.get("lock") or {}).get("hash"), "engine_sha256": (card.get("rules") or {}).get("code_hash")}
    for k, v in want.items():
        if payload.get(k) != v:
            errs.append(f"signed payload {k} = {payload.get(k)!r} does not match the card ({v!r})")
    if payload.get("card_sha256") != card_sha256(card):
        errs.append("the card changed after it was signed (card_sha256 does not match)")
    if card_dir is not None and outputs_file(card) and payload.get("outputs_sha256") != outputs_sha256(card, card_dir):
        errs.append("the outputs file changed after the card was signed (outputs_sha256 does not match)")
    seeds = payload.get("seeds")
    if not isinstance(payload.get("n_seeds"), int) or payload["n_seeds"] < MIN_SEEDS:
        errs.append(f"signed with fewer than {MIN_SEEDS} seeds per arm")
    elif not isinstance(seeds, dict) or not seeds or min(len(v) if isinstance(v, list) else 0 for v in seeds.values()) != payload["n_seeds"]:
        errs.append("signed n_seeds does not match the signed seed lists")
    return errs
