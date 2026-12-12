# RESULTS — string theory meets DESI (swampland vs evolving dark energy), v1

Lock 90f627e. Cell recorded in Claude Science. All three predictions SURVIVED.
(The root-finding bracket for lambda was narrowed from [0.05, 3] to [0.05, 2] after the first run failed: for
lambda above about sqrt(3) exponential quintessence cannot reach Omega_phi = 0.69, so no solution exists there.
This is a numerical detail of the search, not a change to the model or the predictions.)

| DESI row | implied lambda | model w0 | model wa | DESI wa | gap (in DESI sigma) |
|---|---|---|---|---|---|
| +Pantheon+ | 1.02 | -0.838 | -0.24 | -0.62 | 2.0 |
| +Union3 | 1.46 | -0.667 | -0.45 | -1.09 | 2.4 |
| +DESY5 | 1.26 | -0.752 | -0.35 | -0.86 | 2.6 |
S1 implied slope in [0.5, 2]: SURVIVED (1.02-1.46; all >= 1, my reference for the swampland's c).
S2 the rolling field cannot follow DESI's wa (gap > 1 sigma): SURVIVED (2.0-2.6 sigma, every row).
S3 code check: w never drops below -1 for lambda 0.5, 1, 2 (min w = -1.0, reached only in the frozen past): SURVIVED.

Reading: the slope that DESI's w0 calls for is order one, exactly the size the swampland conjecture asks of
string theory. But no such rolling field reproduces DESI's full shape: DESI's w0 + wa < -1 means dark energy was
phantom (w < -1) in the past, which a single canonical scalar cannot do. So string theory's preferred kind of dark
energy fits DESI's present value and conflicts with its history: either DESI's past-phantom signal fades with
more data, or dark energy needs more than one simple rolling field (interacting dark sector, modified gravity).
Label: CONJECTURE; simplest potential; central values only; no likelihood fit.
