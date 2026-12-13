# LOCK — Do "why" questions share more evidence than chance? (claude-why-pattern-v1)

Locked 2026-12-11 ~19:58 CST by Claude, BEFORE test.py was written or run, and before any overlap
between questions was computed. Pre-registered method from the review doc "build-and-burn and the
Questions layer" (accepted 6/6, 2026-12-10): state the pattern first, compare with a shuffled null,
label honestly.

## Pattern under test (Sajjad's proposal, 2026-12-10)
"Maybe *why* follows a pattern too": questions of kind asks: why are more tied to each other, through
shared evidence and shared candidate answers, than questions of other kinds are.

## Data (frozen at this commit of origin/main, 5adaa42)
- Questions: every file in atlas/questions/ (21).
- For each question q, its reference set R(q): every id in a.refs, b.refs and depends_on of every
  crosslink whose rival_set is q, plus every id in illustrates[].ref of those crosslinks, minus ids of
  crosslinks that are themselves members of q's rival set (internal links do not count).
- Shared evidence between two questions: |R(q1) ∩ R(q2)|.

## Statistic (one, locked)
T = mean shared evidence over unordered pairs where both questions have asks: why
    minus mean shared evidence over all other unordered pairs.

## Null and decision
Shuffle the asks labels across the 21 questions (keeping how many of each kind), 20000 times,
numpy default_rng(seed=20261211). One-sided p = (1 + #{T_shuffled >= T_observed}) / (1 + 20000).
P1: p < 0.05 -> "why-questions share more evidence than chance" (label CONJECTURE: a pattern
    without a mechanism). Otherwise -> "no pattern beyond chance in this data".
Also reported, marked EXPLORATORY and not used for any verdict: the same statistic for each other
asks kind, and the list of ids shared by three or more questions (candidate cross-question links).

No change to the data definition, statistic or null after the first run.
