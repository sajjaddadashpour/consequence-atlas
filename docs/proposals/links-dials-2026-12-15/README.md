# Links for the six open dials (proposal, Claude first draft, 2026-12-15)

**Update (2026-12-15, atlas@locked-2026-12-15a):** three of these went live after Sajjad approved it: `l.s05.weak-scale-nuclei`, `l.s08.theta-hoyle` and `l.s07.q-cooling`. Their files moved to `atlas/links/`; see `docs/locks/LOCKED_DIAL_LIMITS_3.md`. The other three files here are still drafts.

**Update (2026-12-16, atlas@locked-2026-12-16a):** after a source check, `l.s07g.baryon-silk` and `l.s09.q-encounters` went live (moved to `atlas/links/`; see `docs/locks/LOCKED_DIAL_LIMITS_2B.md`). `l.s07.baryon-fragmentation` stays here: TARW 2006 gives three different thresholds for it (Table 4: 100; sec. III B 2 eq. 39: 300, or 12 for the first galaxies), so its cut is not settled.

Drafts only, in the same form as `docs/proposals/links-batch1` (PR 10). They are not in `atlas/links/`, not in the engine (`site/engine/atlas.js`), and change no verdict on the site. Each one passes `link.schema.json` and `python3 -m verify` when copied into `atlas/links/` (checked this session, then removed). To go live, each needs a LOCKED note by the Physicist, a matching `add(...)` in `linksOf()` in the engine, and the six new dials added to the engine's `DIAL_DEFS` and `normalizeDials`.

The windows come from the papers, read this session as extracted PDF text (not the printed page). Unit conversions into dial units are ours and are written out in each file's `assumptions`.

| proposed link | step | dial cut (dial units) | label | from |
|---|---|---|---|---|
| `l.s07.q-cooling` | galaxies -> stars | fluctuation-amplitude > 0.05 | IMPORTED | Tegmark & Rees 1998 sec. 3; TARW 2006 Table 4 |
| `l.s09.q-encounters` | stars -> planets | fluctuation-amplitude < 5 | CONJECTURE | Tegmark & Rees 1998 sec. 4.1 (authors: most uncertain) |
| `l.s07g.baryon-silk` | gravity -> galaxies | baryon-asymmetry < 5.36 | DERIVED-UNDER-ASSUMPTION | TARW 2006 Table 4 (Silk damping) + Planck 2018 densities |
| `l.s07.baryon-fragmentation` | galaxies -> stars | baryon-asymmetry > 0.0536 | DERIVED-UNDER-ASSUMPTION | TARW 2006 Table 4 (disk fragmentation) + Planck 2018; threshold read from garbled table text, check it |
| `l.s05.weak-scale-nuclei` | stable atoms -> periodic table | weak-scale < 5 | IMPORTED | Agrawal, Barr, Donoghue & Seckel 1998 sec. 3 |
| `l.s08.theta-hoyle` | stars -> carbon (Hoyle) | strong-cp-angle < 0.19 rad | IMPORTED | Ubaldi 2010 sec. 3.2 (resonance above threshold) |

## No link drafted

- **neutrino-mass.** Tegmark, Vilenkin and Pogosian 2005 find that heavier neutrinos suppress galaxy formation gradually (exponential in the neutrino fraction, sec. II, eq. 13). They assume, but do not derive, strong suppression well above 10 eV. A cut would be our invention, so none is drafted.
- **spatial-curvature.** Freivogel, Kleban, Rodriguez Martinez and Susskind 2006 give the bound at decoupling: (1 - Omega)_dc < (5/3) delta rho / rho (eq. 3.12), which with delta rho / rho of about 1e-3 means a_dc H_dc > 30 (eq. 3.14). Turning that into today's Omega_k needs a derivation through matter and Lambda domination, like derive.d10 does for Lambda. That derivation is the next step; it is not guessed here.

## Corrections found while reading

- Ubaldi 2010's conclusion is that the deuteron barely changes but carbon and oxygen yields change tenfold at 2 to 3 degrees. The strong-cp-angle dial's plain text first said the effects were "not dramatic"; it now follows the conclusion (fixed on PR 103).
