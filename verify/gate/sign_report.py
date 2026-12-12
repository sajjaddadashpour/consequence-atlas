"""Sign a gate report with the authoritative key (CI only).

    python3 -m verify.gate.sign_report --report gate-out/report.json --out attestations.json [--only CARD_ID ...]

The private key is read from the environment variable named by --key-env (default GATE_SIGNING_KEY,
PEM or OpenSSH text) and the key id from --key-id-env (default GATE_KEY_ID). It is never read from or written to
a file. Only cards the gate itself promoted (status ok, label above CONJECTURE) are signed, and only
when the report was made with the engine in this checkout.
"""
from __future__ import annotations

import argparse
import json
import os
import sys
from datetime import datetime, timezone
from pathlib import Path

from cryptography.hazmat.primitives import serialization
from cryptography.hazmat.primitives.asymmetric.ed25519 import Ed25519PrivateKey

from . import attest, sign
from .gate import LADDER, ROOT, engine_sha


def find_card(card_id: str) -> Path | None:
    for top in ("cards", "dead-ends"):
        for p in (ROOT / top).rglob("card.json"):
            if p.parent.name == card_id:
                return p
    return None


def load_private_key(text: str):
    """PKCS#8 PEM (openssl genpkey) or the OpenSSH format that Windows' built-in ssh-keygen writes."""
    data = text.strip().encode() + b"\n"
    if b"BEGIN OPENSSH PRIVATE KEY" in data:
        return serialization.load_ssh_private_key(data, password=None)
    return serialization.load_pem_private_key(data, password=None)


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(prog="python3 -m verify.gate.sign_report")
    ap.add_argument("--report", required=True)
    ap.add_argument("--out", required=True)
    ap.add_argument("--only", nargs="*", default=[], help="sign only these card ids")
    ap.add_argument("--key-env", default="GATE_SIGNING_KEY")
    ap.add_argument("--key-id-env", default="GATE_KEY_ID")
    ap.add_argument("--require-key", action="store_true", help="exit 1 instead of 0 when the key is not set (CI)")
    a = ap.parse_args(argv)

    pem, key_id = os.environ.get(a.key_env, ""), os.environ.get(a.key_id_env, "").strip()
    if not pem.strip() or not key_id:
        print(f"{a.key_env} or {a.key_id_env} is not set: nothing signed.")
        Path(a.out).write_text("[]")
        return 1 if a.require_key else 0
    if not attest.KEY_ID_RE.match(key_id):
        print(f"{a.key_id_env} must look like 'gate-<name>'.", file=sys.stderr)
        return 2
    try:
        key = load_private_key(pem)
    except (ValueError, TypeError) as exc:
        print(f"{a.key_env} is not a readable PEM or OpenSSH private key: {type(exc).__name__}", file=sys.stderr)
        return 2
    if not isinstance(key, Ed25519PrivateKey):
        print("The signing key is not Ed25519.", file=sys.stderr)
        return 2
    pub_path = attest.KEYS_DIR / f"{key_id}.pub.pem"
    if not pub_path.is_file() or pub_path.read_bytes().strip() != sign.public_pem(key).strip():
        print(f"verify/gate/keys/{key_id}.pub.pem is missing or does not match the signing key.", file=sys.stderr)
        return 2

    report = json.loads(Path(a.report).read_text())
    esha = engine_sha()
    if report.get("engine_sha256") != esha:
        print("Report has no engine hash or was made with a different engine; refusing to sign.", file=sys.stderr)
        return 2
    ts = datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
    atts = []
    for r in report["results"]:
        if a.only and r["card_id"] not in a.only:
            continue
        if r["status"] != "ok" or r["label"] not in LADDER[1:]:
            continue
        p = find_card(r["card_id"])
        if p is None:
            continue
        card = json.loads(p.read_text())
        if card.get("rules", {}).get("code_hash") != esha:
            continue
        if min((len(v) for v in r.get("seeds", {}).values()), default=0) < attest.MIN_SEEDS:
            print(f"skip {r['card_id']}: fewer than {attest.MIN_SEEDS} seeds per arm", file=sys.stderr)
            continue
        att = sign.sign(attest.payload_for(r, card, esha, ts, report.get("runtime"), card_dir=p.parent), key, key_id=key_id)
        atts.append(att)
    Path(a.out).write_text(json.dumps(atts, indent=1, allow_nan=False))
    print(json.dumps({"signed": len(atts), "key_id": key_id}))
    return 0


if __name__ == "__main__":
    sys.exit(main())
