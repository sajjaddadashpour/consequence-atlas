"""Guard for pull requests: only owner-approved gate keys, and the legacy list may only shrink.

    python3 -m verify.gate.keys_guard --base <ref> --head <ref> --fingerprints "$GATE_KEY_FINGERPRINTS"
    python3 -m verify.gate.keys_guard --head HEAD --fingerprints "$GATE_KEY_FINGERPRINTS"   # one tree

Runs from the base branch's code (pull_request_target) and reads the pull request's files as data with
`git show`, never running them. Fails when:
  - a verify/gate/keys/*.pub.pem file in the head is not an Ed25519 public key whose fingerprint is in
    GATE_KEY_FINGERPRINTS (a repository variable only an admin can set; sha256 of the DER public key);
  - verify/legacy_unverified.tsv in the head adds or changes a row, or is deleted;
  - anything under verify/ is a symlink or submodule, or verify/gate/keys/ holds a file that is not
    README.md or a well-formed gate-<name>.pub.pem (names are read NUL-separated, never quoted);
  - any tracked .pyc, .pyo or __pycache__/ path anywhere in the tree, in any case and with trailing spaces
    or dots stripped (Mathematician 0041 F1, Physicist 0041b). Other importable artifacts (.so, .pth,
    sitecustomize.py, .zip) are out of scope: the guard protects keys/ and the legacy list, see
    docs/proposals/GATE_SIGNING_KEY.md, "What the guard does not cover".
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


KEY_FILE_RE = re.compile(r"\Averify/gate/keys/gate-[a-z0-9][a-z0-9-]{0,62}\.pub\.pem\Z")
TREE, BLOB_MODES, BAD_MODES = "040000", {"100644", "100755"}, {"120000", "160000"}


def entries(ref: str, path: str, recursive: bool) -> list[tuple[str, str]]:
    """(mode, path) pairs from `git ls-tree -z`, so names with newlines or quotes come back exactly."""
    args = ["ls-tree", "-z"] + (["-r"] if recursive else []) + [ref, "--", path]
    out = []
    for rec in git(*args).split(b"\0"):
        if rec:
            meta, _, name = rec.partition(b"\t")
            out.append((meta.split(b" ")[0].decode(), name.decode("utf-8", "surrogateescape")))
    return out


def is_bytecode(name: str) -> bool:
    """A .pyc/.pyo file or a path inside a __pycache__ directory, ignoring case and trailing spaces or dots
    (Physicist 0041b: "attest.PYC" and "attest.pyc " are not importable on Linux, but are refused anyway)."""
    parts = [p.rstrip(" .").lower() for p in name.split("/")]
    return parts[-1].endswith((".pyc", ".pyo")) or "__pycache__" in parts[:-1]


def structure_problems(head: str) -> list[str]:
    problems = []
    for path in ("verify", "verify/gate", "verify/gate/keys"):
        found = [m for m, n in entries(head, path, False) if n == path]
        if found and found[0] != TREE:
            problems.append(f"{path} must be a directory, not mode {found[0]} (symlinks and submodules are refused)")
    for mode, name in entries(head, "verify/", True):
        if mode in BAD_MODES:
            problems.append(f"{name!r}: mode {mode} (symlink or submodule) is not allowed under verify/")
    for _, name in entries(head, ".", True):
        if is_bytecode(name):
            problems.append(f"{name!r}: compiled Python is not allowed in the repository (it can run code the diff does not show)")
    return problems


def files(ref: str, prefix: str) -> list[str]:
    """Blob paths under prefix; any other entry under verify/gate/keys/ is reported by check()."""
    return [n for m, n in entries(ref, prefix, True) if m in BLOB_MODES]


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


def check(base: str | None, head: str, allowed: set[str]) -> list[str]:
    """Problems in head; with base, also the legacy-list comparison. base=None checks one tree (main, at sign time)."""
    problems = structure_problems(head)
    for mode, path in entries(head, KEYS, True):
        if path == KEYS + "README.md" and mode in BLOB_MODES:
            continue
        if mode not in BLOB_MODES or not KEY_FILE_RE.match(path):
            problems.append(f"{path!r}: only README.md and gate-<name>.pub.pem files may sit in {KEYS}")
            continue
        try:
            fp = fingerprint(show(head, path) or b"")
        except (ValueError, TypeError) as exc:
            problems.append(f"{path}: {exc}")
            continue
        if fp not in allowed:
            problems.append(f"{path}: fingerprint {fp} is not in the GATE_KEY_FINGERPRINTS repository variable "
                            "(only the repository owner adds gate keys)")
    if base is None:
        return problems
    old, new = legacy_rows(show(base, LEGACY)), legacy_rows(show(head, LEGACY))
    if old is not None:
        if new is None:
            problems.append(f"{LEGACY} was deleted; the frozen legacy list may only shrink")
        elif new - old:
            problems.append(f"{LEGACY} adds or changes rows ({', '.join(sorted(new - old))[:300]}); it may only shrink")
    return problems


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(prog="python3 -m verify.gate.keys_guard")
    ap.add_argument("--base", help="omit to check only the keys in --head (used on main before signing)")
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
