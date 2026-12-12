# RESULTS — pumps and nucleus v1

Lock 6d9d5a0. The run crashed in the nucleus condition: the locked gain s = 1 + 2 (mean(c) - 1) turns
NEGATIVE when the tissue is depleted (mean(c) < 0.5), so the pumps push the wrong way, a runaway
positive feedback; values overflowed and the SVD failed. Passive and pumps finished but were not saved
before the crash.
Verdicts as locked: R2, R3, R4 KILLED (the nucleus model is unstable); R1 not evaluated in v1.
Lesson: a central blueprint that can reverse its own pumps destroys the tissue. Regulation must keep the
sign of the pumps fixed and only change their strength. v2 (locked separately) uses s = exp(2 (mean(c) - 1)) > 0.
