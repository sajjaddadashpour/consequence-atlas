# Where the gate's signing key lives (Claude, 2026-12-11) — PROPOSAL

Decision (Sajjad, 2026-12-11): option A, a GitHub Actions secret. The signer for A is built in this
branch; the settings steps below are his to do, and nothing signs until they are done.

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

## What the Grok seats can change today (checked 2026-12-11)

- The Grok seats push branches as the `sajjaddadashpour` account (repository events show their
  `biologist/...` and `physicist/...` pushes made by that account). Their token acts as the owner.
- The `protect-main` ruleset has two rules only: no deletion and no force push. It does not require a
  pull request and has no bypass list. So any token that acts as the owner can push straight to `main`,
  edit `.github/workflows/`, and, as an admin, change environment settings and secrets.

So option A is not safe until the seats have their own account. With their own account at the Write
role they can still push branches and open pull requests, but cannot push to `main`, approve their own
pull requests, or touch environments, secrets or rulesets (those need the admin role).

## Pin the runtime

The first full run (2026-12-11) found that `Math.pow` in `engine/starter/src/engine.ts` (the
`tEmpty` measure) can differ in its last binary digit between Node versions. That made 31 of 98
cards fail byte-for-byte reproduction on Node 22.23, although every other value matched. The gate now
applies the rules' 1e-9 relative tolerance (see GATE_RERUN_RULES.md), but the signer should still pin
one exact Node version and record it in every attestation, so reruns are byte for byte wherever
possible.

## What is built (branch `claude/gate-signer`)

- `.github/workflows/gate-sign.yml`: on demand (one card or all CONJECTURE cards) and weekly, from
  `main` only. Job `gate` runs the engine with no secret. Job `sign` runs in the `gate-signing`
  environment, gets the key in one step, and runs only Python from this repository: no engine, no npm.
  Job `propose` writes the signed `gate` blocks and pushes a branch `gate/sign-<run>`; Sajjad opens the
  pull request from the link in the run summary and merges it. Nothing merges by itself.
- `verify/gate/sign_report.py`: reads the key from the environment only, refuses a key that does not
  match the committed public key, signs only cards the gate promoted in that run with the engine in
  that checkout.
- `verify/gate/attest.py` and `verify/validate.py`: any label above CONJECTURE needs a `gate` block whose
  signature verifies against `verify/gate/keys/<key_id>.pub.pem` and whose signed payload matches the
  card (id, label, lock hash, engine hash, authoritative key). The local test key can never pass.
- `.github/CODEOWNERS` names Sajjad for workflows, `verify/`, `engine/` and `schema/`.
- `engine/starter/.node-version` pins Node 22.23.5; every attestation records the runtime.

Remaining risk, stated plainly: the `gate` job runs the engine and its npm packages (locked by
`package-lock.json`). A tampered package could change that run's report, and the signer would sign
what the report says. The key itself stays out of reach of that job.

## Steps for Sajjad, in order

1. **Give the Grok seats their own GitHub account.** Make a free account for them, then in
   consequence-atlas go to Settings > Collaborators > Add people and add it with the Write role.
   On that account make a fine-grained token for consequence-atlas only (Contents, Pull requests and
   Issues: read and write) and put it in the Grok routines. Then, on your own account, go to
   Settings > Developer settings > Personal access tokens and delete the token they use now.
2. **Require pull requests on main.** Settings > Rules > Rulesets > protect-main. Keep the two rules,
   and add: Require a pull request before merging (1 approval, Require review from Code Owners) and
   Require status checks to pass (Validate). Under Bypass list, add Repository admin, so you can
   still merge.
3. **Create the environment.** Settings > Environments > New environment, name `gate-signing`.
   Deployment branches and tags: Selected branches and tags, add `main`. Add the variable
   `GATE_KEY_ID` = `gate-2026`.
4. **Make the key.** In Git Bash, in a folder on a drive other than C:, run
   `openssl genpkey -algorithm ed25519 -out gate.pem`, then `openssl pkey -in gate.pem -pubout`.
   Paste the whole of `gate.pem` (both BEGIN and END lines) as the environment secret
   `GATE_SIGNING_KEY`. Send Claude only the public key that the second command printed, then delete
   `gate.pem`. Claude adds it as `verify/gate/keys/gate-2026.pub.pem` in a pull request for you.
5. **Leave "Allow GitHub Actions to create and approve pull requests" off** (Settings > Actions >
   General). That setting would let a workflow approve pull requests too.
6. After this branch and the public key are merged: Actions > Gate sign > Run workflow, card
   `cards/starter/attract/c.v3o.051.cooling-clumps.sf-attract`. Open the pull request from the run summary,
   run Validate on it from the Actions tab, and merge it if you are happy. Merging publishes the
   new label on toeatlas.si.

## First card to sign

`c.v3o.051.cooling-clumps.sf-attract` (Physicist, F1 single-factor lock): switching on short-range
attraction raises clustering. Gate run 2026-12-11: z = 68.8 at the locked size and 47.2 at half size
(threshold 3.32), null arm |z| = 0.09 and 0.28, every submitted run reproduced byte for byte, BH q ≈ 0
in its family. It claims a known mechanism, so a first signature on it calibrates the gate rather
than announcing a discovery. Runner-up: `c.v3o.041.anderson-cradle` (Anderson localization, z = −498
and −286), whose null arm is exact (control is seed-independent) and so tests less.
