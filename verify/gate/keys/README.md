# Gate public keys

Each file here is the public half of a key the gate checker signs with: `<key_id>.pub.pem`,
where `key_id` looks like `gate-<name>` (for example `gate-2026`). Validate accepts a label
above CONJECTURE only when the card's `gate` block carries a signature that verifies against
one of these files and whose signed payload matches the card (id, label, lock hash, engine hash).

The private half never enters this repository. It is the `GATE_SIGNING_KEY` secret of the
`gate-signing` environment, which only runs on main (see `.github/workflows/gate-sign.yml`
and `docs/proposals/GATE_SIGNING_KEY.md`).

Adding or replacing a file here changes who can promote cards, so it is an owner decision. The Keys guard
check fails any pull request whose files here are not listed by fingerprint in the repository variable
`GATE_KEY_FINGERPRINTS`, which only the owner sets.
To retire a key, delete its file: every card it signed then fails Validate until it is re-signed.
A fingerprint approves a key, not a name: the same public key saved under a second `gate-<name>` id also
passes. If a private key may have leaked, see "If the private key may have leaked" in
`docs/proposals/GATE_SIGNING_KEY.md` (delete the secret first, then the fingerprint and the file).
The local test key (`local-test-key-NOT-AUTHORITATIVE`) never matches the `gate-` pattern.
