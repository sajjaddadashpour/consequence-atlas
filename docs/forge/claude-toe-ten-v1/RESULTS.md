# RESULTS — claude-toe-ten-v1 (ten cross-field attempts)

LOCK.md commit 85239c4 came before test.py. One run, no changes. Raw numbers: output.txt.
Of 13 locked predictions, 12 held and 1 was KILLED. Most were KNOWN-ANSWER calibrations, so this
mostly shows that the method reproduces the literature. The OPEN items are A3b, A5-notable, A8 and A10.

| # | Field bridge | Attempt | Verdict | What we learned |
|---|---|---|---|---|
| A1 | particles | Koide Q for e, mu, tau = 2/3 | SURVIVED (0.93 sigma) | Holds to 1e-5. A p/q that close arises by chance ~5e-4, but Koide was picked from many tried relations, so this is CONJECTURE |
| A2 | particles | Koide for quarks | SURVIVED (fails: +27%, +10%) | Not universal. If Koide is real, it is lepton-specific (or scheme-dependent) |
| A3 | particles x cosmology | Koide for neutrinos | P3a SURVIVED (not blind); P3b SURVIVED | Needs a negative lightest root. Gives m1 = 0.36 meV, sum = 0.0592 eV: a sharp, falsifiable prediction just under DESI's 0.0642 |
| A4 | numerology | Wyler alpha | SURVIVED (wrong by 4031 sigma) | Zero family-G formulas do as well (expected 0.012): "numerically notable yet false". Being notable is not evidence |
| A5 | numerology | Lenz 6 pi^5 | physics SURVIVED (wrong); notable KILLED | 54 formulas of the same family match as well. 6 pi^5 is plain luck |
| A6 | gravity x cosmology | Dirac Gdot/G = -1/t0 | SURVIVED (excluded, 954 sigma) | Any "G tracks cosmic age" idea must screen locally |
| A7 | particles | one-loop unification | SURVIVED | SM crossings span 4.0 decades; MSSM (1 TeV) spans 0.42, alpha3 off by 2.4% at ~1e16 GeV |
| A8 | cosmology x neutrinos | CPT-symmetric universe, m_lightest = 0 | P8a, P8b SURVIVED | NO sum 0.0588 eV survives DESI; inverted branch (0.1004) excluded |
| A9 | number theory x quantum chaos | Riemann zeros vs GUE | SURVIVED | KS D = 0.043 (GUE) vs 0.322 (Poisson). GUE p = 0.046 is a mild deviation at 1000 zeros: plausibly the known finite-height correction, not checked here |
| A10 | metrology x statistics | Benford in 392 CODATA constants | SURVIVED (p = 0.084) | Not rejected, but there is an excess of leading 1s (141 vs 118) and the units are human choices. Weak, ANALOGY-ONLY |

## The cross-field finding
A3 and A8 come from unrelated ideas (a mass formula, and a mirror-universe cosmology). Both predict a
sum of neutrino masses near 0.059 eV, which is the floor of the normal ordering. Both survive the
DESI+CMB bound used in the lock (0.0642). Combinations with more CMB data push the bound to ~0.057-0.059,
which is at or below that floor, while w0wa dark energy relaxes it to 0.163. So the neutrino floor, the
evolving-dark-energy question and the Hubble strain (claude-hubble-gap-de-v1) touch through the same
data. Candidate links: shares_mechanism(A3, A8: "lightest neutrino nearly massless") and
strains(neutrino-mass question, by de-rival-evolving-w: easier).

## Lessons for v2
1. Pre-registering the null family is what separated Wyler (notable) from Lenz (luck). Keep it.
2. Next OPEN tests: the Koide-nu effective Majorana mass m_bb and m_beta (falsifiable by future 0nubb and
   KATRIN-class data); and a scan of Koide-like Q over all triples of known particles to estimate how
   special the lepton triple is (true look-elsewhere for A1).
