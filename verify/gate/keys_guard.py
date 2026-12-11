"""Guard for pull requests: only owner-approved gate keys, and the legacy list may only shrink.

    python3 -m verify.gate.keys_guard --base <ref> --head <ref> --fingerprints "$GATE_KEY_FINGERPRINTS"

Runs from the base branch's code (pull_request_target) and reads the pull request's files as data with
`git show`, never running them. Fails when:
  - a verify/gate/keys/*.pub.pem file in the head is not an Ed25519 public key whose fingerprint is in
    GATE_KEY_FINGERPRINTS (a repository variable only an admin can set; sha256 of the DER public key);
  - verify/legacy_unverified.tsv in the head adds or changes a row, or is deleted.
A validator in the pull request itself cannot protect these files, because the same pull request could
change the validator; this check runs code the pull request cannot change.
"""
from __future__ import annotations

import argparse
import hashlib
import re
import subprocess
import sys

from cryptography.hazmat.primitives import serialization
from cryptography.hazmat.primitives.asymmetric.ed25519 import Ed25519PublicKey

KEYS = "verify/gate/keys/"
LEGACY = "verify/legacy_unverified.tsv"


def git(*args: str) -> bytes:
    return subprocess.run(["git", *args], check=True, capture_output=True).stdout


def files(ref: str, prefix: str) -> list[str]:
    out = git("ls-tree", "-r", "--name-only", ref, "--", prefix).decode()
    return [line for line in out.splitlines() if line]


def show(ref: str, path: str) -> bytes | None:
    try:
        return git("show", f"{ref}:{path}")
    except subprocess.CalledProcessError:
        return None


def fingerprint(pem: bytes) -> str:
    key = serialization.load_pem_public_key(pem)
    if not isinstance(key, Ed25519PublicKey):
        raise ValueError("not an Ed25519 public key")
    der = key.public_bytes(serialization.Encoding.DER, serialization.PublicFormat.SubjectPublicKeyInfo)
    return "sha256:" + hashlib.sha256(der).hexdigest()


def legacy_rows(text: bytes | None) -> set[str] | None:
    if text is None:
        return None
    return {line.strip() for line in text.decode("utf-8").splitlines() if line.strip() and not line.startswith("#")}


def check(base: str, head: str, allowed: set[str]) -> list[str]:
    problems = []
    for path in files(head, KEYS):
        if not path.endswith(".pub.pem"):
            continue
        try:
            fp = fingerprint(show(head, path) or b"")
        except (ValueError, TypeError) as exc:
            problems.append(f"{path}: {exc}")
            continue
        if fp not in allowed:
            problems.append(f"{path}: fingerprint {fp} is not in the GATE_KEY_FINGERPRINTS repository variable "
                            "(only the repository owner adds gate keys)")
    old, new = legacy_rows(show(base, LEGACY)), legacy_rows(show(head, LEGACY))
    if old is not None:
        if new is None:
            problems.append(f"{LEGACY} was deleted; the frozen legacy list may only shrink")
        elif new - old:
            problems.append(f"{LEGACY} adds or changes rows ({', '.join(sorted(new - old))[:300]}); it may only shrink")
    return problems


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(prog="python3 -m verify.gate.keys_guard")
    ap.add_argument("--base", required=True)
    ap.add_argument("--head", required=True)
    ap.add_argument("--fingerprints", default="")
    a = ap.parse_args(argv)
    allowed = set(re.findall(r"sha256:[0-9a-f]{64}", a.fingerprints))
    problems = check(a.base, a.head, allowed)
    for p in problems:
        print(p, file=sys.stderr)
    print(f"keys-guard: {len(problems)} problem(s); {len(allowed)} approved key fingerprint(s)")
    return 1 if problems else 0


if __name__ == "__main__":
    sys.exit(main())
