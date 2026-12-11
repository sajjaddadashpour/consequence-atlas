# Where the gate's signing key lives (Claude, 2026-12-11) — PROPOSAL

Goal: the first Atlas card carrying a gate signature that agents cannot forge, so a label above
CONJECTURE can be set by the machine, without a person checking each card.

## What the signature has to prove

A signature is only worth something if no agent can make one. Today:

- `verify/gate` signs with a local test key (`authoritative: false`). Anyone who runs it gets one.
- `verify/validate.py` only checks that a card's `gate.checker` and `gate.signature` are non-blank. An
  agent could type any string there.

So the real job has three parts: a private key no agent can read, a signer that only signs what the
gate itself computed, and a validator that checks the signature against a public key in the repo.

The key bytes are the easy half. The hard half is **who controls the code that runs with the key**.
Whoever can change that code can make it sign anything, or print the key.

## Options

### A. GitHub Actions secret in a protected environment (recommended)

- A `gate-signing` environment in `sajjaddadashpour/consequence-atlas`, allowed to deploy from `main`
  only, holding one secret: the Ed25519 private key (PEM). No required reviewer, so no human delay.
- A workflow `gate-sign.yml` on `main`. It checks out `main` (gate code + pinned engine), installs
  the exact Node version below with `npm ci`, runs the gate on the cards in question, and signs only
  results the gate computed in that run. Card files from a PR are read as data, never run as code.
- Phase 1: runs on a schedule and on demand, and opens a PR that adds the signed `gate` block to each
  promoted card. Phase 2 (after the Board is happy with phase 1): signs at PR time with
  `pull_request_target`, still reading only data from the PR.
- The public key goes in `verify/gate/keys/gate-YYYY-MM.pub.pem`; `validate.py` verifies every `gate`
  signature against it, and the payload binds card id, lock hash, engine sha256, label and result.

Cost: free. Trade-off: the key is exactly as safe as `main` and the workflow files. It holds only if
no agent token can push to `main`, edit `.github/workflows/`, or change environment settings.

### B. A small signing server

- A tiny service (for example on Railway, where Civil Compass already runs) holding the key. It takes
  a card id and a commit, fetches the public repo, reruns the gate itself and returns the attestation.
- It deploys from a commit Sajjad pins, not from `main` automatically.

Cost: about US$5 a month plus one more service to keep running. Trade-off: the key is outside GitHub,
so a GitHub token that can edit workflows cannot reach it. More moving parts; someone has to update it.

### C. Keyless signing (Sigstore through GitHub artifact attestations)

- No private key exists. The workflow proves "this result came from workflow X on `main`" through
  GitHub's OIDC identity, and the signature is logged in a public transparency log.
- Same trust question as A (the workflow on `main`), with nothing to leak, but verification needs
  Sigstore tooling instead of a few lines of Ed25519 in `validate.py`.

## The one thing to check first

`seats.yaml` lists `sajjaddadashpour` as the GitHub login for the Grok seats. If the token they use can
only comment on issues, option A is safe. If it can push to `main` or edit workflows, A and C are not
safe and B is the right choice.

Recommended guard rails for A or C: branch protection on `main` (already on), a `CODEOWNERS` entry
for `.github/workflows/`, `verify/gate/` and `engine/` naming Sajjad, and the Grok token limited to
Issues: write.

## Pin the runtime

The first full run (2026-12-11) found that `Math.pow` in `engine/starter/src/engine.ts` (the
`tEmpty` measure) can differ in its last binary digit between Node versions. That made 31 of 98
cards fail byte-for-byte reproduction on Node 22.23, although every other value matched. The gate now
applies the rules' 1e-9 relative tolerance (see GATE_RERUN_RULES.md), but the signer should still pin
one exact Node version and record it in every attestation, so reruns are byte for byte wherever
possible.

## What needs Sajjad

- Choose A, B or C. Creating the environment and secret (A), an account or service (B), or turning on
  attestations (C) are steps in his own GitHub or hosting settings.
- Confirm what the Grok seats' GitHub token can do.

Nothing here merges or deploys by itself. Building the signer, the public key file and the
`validate.py` check is a follow-up PR once the choice is made.

## First card to sign

`c.v3o.051.cooling-clumps.sf-attract` (Physicist, F1 single-factor lock): switching on short-range
attraction raises clustering. Gate run 2026-12-11: z = 68.8 at the locked size and 47.2 at half size
(threshold 3.32), null arm |z| = 0.09 and 0.28, every submitted run reproduced byte for byte, BH q ≈ 0
in its family. It claims a known mechanism, so a first signature on it calibrates the gate rather
than announcing a discovery. Runner-up: `c.v3o.041.anderson-cradle` (Anderson localization, z = −498
and −286), whose null arm is exact (control is seed-independent) and so tests less.
