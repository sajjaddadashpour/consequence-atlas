"""Authoritative gate attestations: payloads, the card `gate` block and its verification.

A card's `gate` block is {checker, key_id, payload, signature}. It verifies only if:
  - key_id names a public key committed under verify/gate/keys/<key_id>.pub.pem and is not a local test key;
  - signature is Ed25519 over canonical(payload) with that key;
  - payload says authoritative=true, carries the same key_id, and matches the card's id, label,
    lock hash and engine hash.
The private key never lives in the repository. See docs/proposals/GATE_SIGNING_KEY.md.
"""
from __future__ import annotations

import base64
import re
from pathlib import Path

from . import sign

ROOT = Path(__file__).resolve().parents[2]
KEYS_DIR = ROOT / "verify/gate/keys"
CHECKER = "verify/gate (consequence-atlas gate-sign workflow)"
KEY_ID_RE = re.compile(r"^gate-[a-z0-9][a-z0-9-]{0,62}$")


def payload_for(result: dict, card: dict, engine_sha256: str, timestamp: str, runtime: str | None = None) -> dict:
    """Payload signed for one gate result (a CardResult as dict). Same fields as the local prototype."""
    r = result
    p = {"card_id": r["card_id"], "lock_hash": card["lock"]["hash"], "engine_sha256": engine_sha256, "label": r["label"],
         "result": {"measure": r["measure"], "full": r["full"], "half": r["half"], "null_full": r["null_full"], "null_half": r["null_half"],
                    "null_full_confirm": r["null_full_confirm"], "null_half_confirm": r["null_half_confirm"], "null_confirmed": r["null_confirmed"],
                    "q": r["q"], "repro": [r["repro_matched"], r["repro_checked"]], "repro_tolerance": r.get("repro_tolerance", 0), "status": r["status"]},
         "seeds": r["seeds"], "timestamp": timestamp}
    if runtime:
        p["runtime"] = runtime
    return p


def gate_block(att: dict, checker: str = CHECKER) -> dict:
    """The card `gate` field for a signed attestation {payload, signature}."""
    return {"checker": checker, "key_id": att["payload"]["key_id"], "payload": att["payload"], "signature": att["signature"]}


def verify_gate_block(card: dict, keys_dir: Path = KEYS_DIR) -> list[str]:
    """Problems with the card's gate block; [] means it verifies."""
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
    return errs
