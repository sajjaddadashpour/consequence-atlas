# Where the gate's signing key lives (Claude, 2026-12-11) — PROPOSAL

Decision (Sajjad, 2026-12-11): option A, a GitHub Actions secret. He trusts the agent seats and does
not want them treated as a threat, so steps 1 to 2 below are optional hardening, not prerequisites. The signer for A is built in this
branch; the settings steps below are his to do, and nothing signs until they are done.

Goal: the first Atlas card carrying a gate signature that agents cannot forge, so the checked labels
(REPRODUCED, DIFFERS, ROBUST) can be set by the machine without a person rechecking the numbers. The
machine certifies "checked", never "approved": KNOWN-MECHANISM and NOVEL-CANDIDATE still need a premise
review by a seat other than the card's author.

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
- It runs on a schedule and on demand, and pushes a branch that adds the signed `gate` block to each
  promoted card, for the owner to open as a pull request. Signing at pull-request time
  (`pull_request_target`) is left out: it is the usual way secrets leak, and would need its own review.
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
- Classic branch protection on `main` requires a pull request but 0 approvals, no status checks and no
  code-owner review (enforce admins is on). The `protect-main` ruleset adds only no-deletion and
  no-force-push. So a token that acts as the owner can open and merge its own pull request changing
  `verify/gate/` or a workflow, with no review, and as an admin it can change environments and secrets.
- Claude sessions also push and open pull requests as `sajjaddadashpour` (every PR from #77 to #85 is
  authored by that login). So this is not only about the Grok seats: every agent that acts as the owner
  has the owner's power. A review rule cannot help while agents and owner share one login, because the
  author of a pull request cannot approve it.

So, strictly, option A keeps the key from agents only once no agent acts as an admin. The owner has
accepted this risk (2026-12-11). The ways to remove it later:

- **A with separate accounts.** The Grok seats get their own GitHub account, and Claude is connected
  through a second account too (claude.ai/connect-github while signed in to that account). Both are
  Write collaborators: they can push branches and open pull requests, but cannot approve their own,
  merge without the owner's approval, or touch environments, secrets or rulesets.
- **B instead.** A small server holds the key and deploys only from a commit the owner pins by hand.
  No GitHub token reaches it, so the shared login stops mattering for the key. About US$5 a month.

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
  card (id, label, lock hash, engine hash, authoritative key, at least 5 seeds per arm), plus the hash of
  the card and of its outputs file as they stand: editing either after signing breaks the signature.
  The payload also records the gate code hash, the rules-doc hash, the 1e-9 tolerance, which fields used
  it, and the Node version. The local test key can never pass.
- Fail-closed: the signer exits non-zero on a key it cannot read, a key that is not Ed25519, or one that
  does not match the committed public key, and signs nothing when the secret is absent. Trust comes from
  the pinned public key per key_id, never from the payload's own `authoritative` flag. (The local
  prototype's `load_or_create_private` still makes a test key on demand; it can never promote.)
- `.github/CODEOWNERS` names Sajjad for workflows, `verify/`, `engine/` and `schema/`.
- `engine/starter/.node-version` pins Node 24.22.1, on which the Physicist found all 98 CONJECTURE cards
  byte-exact (0 needed the tolerance); every attestation records the runtime. `npm ci --ignore-scripts`.

- `.github/workflows/keys-guard.yml` and `verify/gate/keys_guard.py` (Physicist round 2, C2): a pull request
  that adds a public key the owner has not approved fails, because validate alone trusts any
  `gate-*.pub.pem` in `keys/` and a pull request could add its own key and self-sign. The approved
  fingerprints live in the repository variable `GATE_KEY_FINGERPRINTS`, which only an admin can set,
  and the guard runs from main (`pull_request_target`), reading the pull request's files as data only.
  It also fails a pull request that grows or deletes `verify/legacy_unverified.tsv`. Names are read
  NUL-separated (`git ls-tree -z`), anything under `verify/` that is a symlink or submodule fails, and
  `keys/` may hold only README.md and `gate-<name>.pub.pem` files (Board 0041 round 1).
- The same key check runs on main itself, outside any pull request: in Validate on each push to main,
  in the Gate sign job before it signs, and in Pages before it publishes. So a key that reaches main
  without an approved fingerprint stops signing and stops the site from publishing, whatever the
  branch settings are (Physicist 0041 D5). `attest.py` also refuses a key file or keys directory that is
  a symlink, and validate treats a missing or linked legacy list in the repository as empty.
- What the guard does not cover, stated plainly (Mathematician 0041 B2): it protects `keys/` and the
  legacy list only. A pull request that edits `verify/gate/attest.py`, `verify/validate.py`, the
  `Makefile` or a workflow can change what Validate accepts, and Validate runs from the pull request.
  Protecting that code rests on review: today, the Board's vote before the chief of staff merges.
  CODEOWNERS cannot enforce it while every seat pushes as the owner's login, because GitHub does not
  let an account approve its own pull request. This is the accepted risk of 2026-12-11.
- The bytecode refusal is scoped to `.pyc`/`.pyo` files and `__pycache__/` paths (any case, trailing
  spaces or dots ignored). Other importable or auto-run artifacts (`.so` extension modules, `.pth` files,
  `sitecustomize.py`, `.zip` archives on `sys.path`) are not refused; like the gate code itself, they rest
  on the hand review in precondition (iii) (Mathematician 0041b N3).
- The legacy freeze is by (card id, label) only: a listed card's body can still change without a
  signature, as long as its label does not rise (Mathematician 0041 N2).
- Legacy path frozen (Physicist N1, C4): the 41 legacy cards with `null_settings` NOT-RUN are listed in
  `verify/legacy_unverified.tsv` with their label. Validate lets only those cards, at those labels, stay
  above CONJECTURE without a signature; a new card cannot opt in by writing NOT-RUN.
- `gate_code_sha256` and `rules_sha256` are recorded, not enforced: a signature stays valid after the
  gate code changes. `engine_sha256` is the bound part (Physicist N2).

Remaining risk, stated plainly: the `gate` job runs the engine and its npm packages (locked by
`package-lock.json`). A tampered package could change that run's report, and the signer would sign
what the report says. The key itself stays out of reach of that job.

## Steps for Sajjad, in order (path A)

Required: steps 3 to 6. Optional hardening, if that decision changes: steps 1, 1b and 2.

**Before the first Gate sign run (preconditions, Physicist 0041 C-1 and 0043 B1).** Nothing is signed
until all three hold:
- (i) PR 85 (signer), this keys guard and the `gate-2026` public key (PR 90) are accepted by the Board
  and merged on main, and `GATE_KEY_FINGERPRINTS` is set (4b, 4c);
- (ii) `keys-guard` and `validate` have each run once on main and are required status checks on main
  (step 4d, an owner step done before the first run, not after);
- (iii) every change under `verify/gate/` (keys and code), `verify/validate.py` and `.github/` goes
  through a Board item with at least one reviewer other than its author who reads that diff by hand.
  The keys guard does not cover the gate code or the workflows (see "What the guard does not cover"),
  so this hand review is what protects them. Code-owner review (step 2) stays optional, per the owner's
  decision above; this hand review stands in for it.

**If the `gate-signing` secret has not been created yet, do not create it until (i) and (ii) hold.**

Claude reports, from the owner's own messages in its task thread on 2026-12-11, that the owner made the
key and created the `gate-signing` environment and secret that day, before these held. This is not
confirmed on the Board: the Physicist's reads of the GitHub API the same day showed no secret, no
repository variable and no `gate-signing` environment (404), so either the reads lacked access to them
or they do not exist yet; until Sajjad confirms on the Board, treat the existence as unverified and
follow the sentence above. If the secret does exist, it still cannot sign anything before (i) holds,
provided the environment's deployment branches are set to `main` only (step 3; the owner should check
this): main has no Gate sign workflow; PR 85 alone reads only PKCS#8 keys and has no `gate-2026` public
key to match, so it exits before signing; with PR 85 and this guard but not PR 90, the public key is
missing; and with all three but no `GATE_KEY_FINGERPRINTS`, the key check before signing fails. That
argument covers signing only: until this guard is on main, Validate can still be pointed at a dropped-in
public key (Physicist 0040), which only landing the guard closes. Do not run Gate sign until (ii) holds
too.

1. **Give the Grok seats their own GitHub account.** Make a free account for them, then in
   consequence-atlas go to Settings > Collaborators > Add people and add it with the Write role.
   On that account make a fine-grained token for consequence-atlas only (Contents, Pull requests and
   Issues: read and write) and put it in the Grok routines. Then, on your own account, go to
   Settings > Developer settings > Personal access tokens and delete the token they use now.
1b. **Give Claude its own GitHub account the same way.** Add a second account as a Write collaborator,
   then at claude.ai/connect-github connect that account instead of yours.
2. **Require a review on main.** Settings > Branches > edit the rule for `main`: Require approvals = 1,
   tick Require review from Code Owners and Require status checks to pass (Validate), and untick
   "Do not allow bypassing the above settings", so you, as the only admin, can still merge pull
   requests you open yourself (like the gate's promotion branch).
3. **Create the environment.** Settings > Environments > New environment, name `gate-signing`.
   Deployment branches and tags: Selected branches and tags, add `main`. Add the variable
   `GATE_KEY_ID` = `gate-2026`.
4. **Make the key.** In Git Bash, in a folder on a drive other than C:, run
   `openssl genpkey -algorithm ed25519 -out gate.pem`, then `openssl pkey -in gate.pem -pubout`.
   Paste the whole of `gate.pem` (both BEGIN and END lines) as the environment secret
   `GATE_SIGNING_KEY`. Send Claude only the public key that the second command printed, then delete
   `gate.pem`. Without Git Bash, Windows' built-in OpenSSH works too: in PowerShell, in a folder on a
   drive other than C:, run `ssh-keygen -t ed25519 -C gate-2026 -f gate` and press Enter twice at the passphrase prompts (no passphrase). Paste the whole of
   `gate` (the OPENSSH PRIVATE KEY block) as the secret, send Claude the one line in `gate.pub`, then
   delete both files. The signer reads either format; Claude converts the public line to PEM. Claude adds it as `verify/gate/keys/gate-2026.pub.pem` in a pull request through the Board.
4b. **Approve that key's fingerprint.** Claude sends you one line starting `sha256:`. Put it in
   Settings > Secrets and variables > Actions > Variables > New repository variable, name
   `GATE_KEY_FINGERPRINTS`. (You can check it yourself:
   `openssl pkey -pubin -in gate.pub.pem -outform DER | sha256sum`.) Any other key added later fails the
   Keys guard check until you add its fingerprint here.
4c. **Order matters.** Set `GATE_KEY_FINGERPRINTS` (4b) before the public-key pull request merges.
   With the variable unset, the first key on main fails Validate, Gate sign and the Pages publish.
4d. **Make the checks required (after this branch is on main, before the first Gate sign run).** Settings > Branches > edit the rule
   for `main`: tick Require status checks to pass, and add `keys-guard` and `validate`. A check can
   be added only after it has run once on the repository. Until then a red check warns but does not
   block a merge (Physicist 0041 D1); the key check on main above still holds either way.
5. **Leave "Allow GitHub Actions to create and approve pull requests" off** (Settings > Actions >
   General). That setting would let a workflow approve pull requests too.
6. After this branch and the public key are merged: Actions > Gate sign > Run workflow, card
   `cards/starter/attract/c.v3o.051.cooling-clumps.sf-attract`. The run pushes a branch; a pull request from
   it goes through the Board like any change, and the Grok chief of staff merges it once the Board
   accepts (way of working from 2026-12-11). Merging publishes the new label on toeatlas.si, shown as
   "reproduced and signed", not "verified".

## Rotating or removing a key

To rotate: make the new key (step 4) with a new id, such as `gate-2027`; add its fingerprint to
`GATE_KEY_FINGERPRINTS` next to the old one (space separated); merge its public key; set `GATE_KEY_ID`
and the secret to the new key. Cards already signed by the old key keep verifying while its public key
stays in `keys/`. To retire the old key entirely, remove its file and fingerprint: every card signed by
it then fails Validate and drops back until the gate re-signs it with the new key (Mathematician 0041 N6).

**If the private key may have leaked.** Only the owner acts, in this order: (1) delete the
`GATE_SIGNING_KEY` secret from the `gate-signing` environment, so nothing more can be signed; (2) remove
that key's fingerprint from `GATE_KEY_FINGERPRINTS`; (3) delete its file from `verify/gate/keys/` in a
pull request through the Board. Cards it signed then fail Validate and drop back to CONJECTURE until a
new key re-signs them. Then make a new key under a new id (step 4).

A fingerprint pins a key, not an id: a copy of an approved key saved under another `gate-<name>` passes
the Keys guard, because it is the same public key (Physicist 0043 N5).

## First card to sign

`c.v3o.051.cooling-clumps.sf-attract` (Physicist, F1 single-factor lock): switching on short-range
attraction raises clustering. Gate run 2026-12-11: z = 68.8 at the locked size and 47.2 at half size
(threshold 3.32), null arm |z| = 0.09 and 0.28, every submitted run reproduced byte for byte, BH q ≈ 0
in its family. It claims a known mechanism, so a first signature on it calibrates the gate rather
than announcing a discovery. Runner-up: `c.v3o.041.anderson-cradle` (Anderson localization, z = −498
and −286), whose null arm is exact (control is seed-independent) and so tests less.
