# atlas/attempts

Every attempt at (a piece of) a theory of everything, whether it survived, was killed, was inconclusive, or reduced to known physics. Killed attempts stay, shown as killed.

- `tests/` our own locked test records (verdict_as_locked copied verbatim from the LOCK/results commits).
- `ideas/` hypotheses we have listed or locked but not scored (PENDING / NOT-TESTABLE-YET).
- `programs/` outside attempts from the Phase 2 register (verdict = state in the literature, not a locked atlas test).

Rival sets are not stored here. They are crosslink cards in atlas/crosslinks/physics__physics__attempt-*.yaml (rival_set / rival_role / rivals / relation, Mathematician's 9cadb2e schema), whose b.refs point at these entries. Dark-energy programs joined the existing backfill set q.physics.dark-energy.

Schema: schema/attempt.schema.json. Additive rules in verify/validate.py (`_attempt_rules`) and verify/tests/test_attempts.py: test-records need test.lock and verbatim verdict_as_locked; OPEN only on programs; fringe never ESTABLISHED or MAINSTREAM-HYPOTHESIS; status=contested needs a rival-set crosslink pointing at the entry. There is no CONTESTED label.

Regenerate (from /workspace/physics/swarm/upgrades-pending/2026-12-01-attempts/tools): `python3 build_p1.py && python3 emit_p1.py && python3 build_register.py && python3 make_docs.py` (order matters: build_register writes programs, the rival-set crosslinks, the dark-energy merge, and reverse links into tests/ and ideas/).

## tests (171)

| id | title | label | status | verdict |
|---|---|---|---|---|
| a.test.align-v1 | Alignment checker v1 | CONJECTURE | active | MIXED |
| a.test.align-v2 | Alignment checker v2 (full-copy R3, holdout R4) | CONJECTURE | active | KILLED |
| a.test.align-v3 | Alignment checker v3 (cost vs ban, persistent nudges) | CONJECTURE | active | KILLED |
| a.test.align-v4 | Alignment checker v4 (holdout, resistance, revocable consent) | CONJECTURE | active | MIXED |
| a.test.align-v5 | Alignment checker v5 (two-signal guardian, CUSUM, temptation, evasion) | CONJECTURE | active | MIXED |
| a.test.align-v6 | Alignment checker v6 (dose cap, coupling, help, cap+G2) | CONJECTURE | active | MIXED |
| a.test.archive-depth-v1 | Archive depth v1 (Habsburg): can the past be recovered from records + DNA? | CONJECTURE | active | MIXED |
| a.test.archive-depth-v2 | Archive depth v2 (time-order rule, open population) | CONJECTURE | active | MIXED |
| a.test.audit-01 | PRR audit: Directional difference is real: the primitive pair is +1/−1, not presence vs absence (0/1) | CONJECTURE | active | SURVIVED |
| a.test.audit-02 | PRR audit: Absolute non-being is incoherent | CONJECTURE | active | SURVIVED |
| a.test.audit-03 | PRR audit: “Nothing” as unrealized potential (the leftover of a field that has not selected a direction) | CONJECTURE | active | SURVIVED |
| a.test.audit-04 | PRR audit: When + is registered, − is co-defined at the same time (“mirroring to zero”) | CONJECTURE | active | SURVIVED |
| a.test.audit-05 | PRR audit: Entanglement = the same mirrored cut acknowledged at a remove | CONJECTURE | active | KILLED |
| a.test.audit-06 | PRR audit: Persistence exists only relative to a further reading that takes the pair as the same | CONJECTURE | active | SURVIVED |
| a.test.audit-07 | PRR audit: A law is a sustaining chain of acknowledgments; failed ripples return potential to another try | CONJECTURE | active | SURVIVED |
| a.test.audit-08 | PRR audit: The prism: one ordered process of acknowledgment, read through different slicings as space, time … | CONJECTURE | active | SURVIVED |
| a.test.audit-09 | PRR audit: Any later structure must be a pattern of registrations; no extra observer or container is required … | CONJECTURE | active | SURVIVED |
| a.test.audit-10 | PRR audit: Local “I” is a reinforced program / accountability handle; consciousness is sustained self-reading | CONJECTURE | active | SURVIVED |
| a.test.audit-11 | PRR audit: Resolution-to-zero is a trained bias, not nature’s goal; a directional process need not halt | CONJECTURE | active | SURVIVED |
| a.test.audit-12 | PRR audit: Previous public PRR seeds \ | CONJECTURE | active | INCONCLUSIVE |
| a.test.audit-13 | PRR audit: Account holds logically, not yet as mathematics or physics | CONJECTURE | active | SURVIVED |
| a.test.audit-14 | PRR audit: Path that links “stops” is chosen; inside a stop the next relation is often forced | CONJECTURE | active | SURVIVED |
| a.test.audit-15 | PRR audit: Reversal parity as *the* first invariant | CONJECTURE | active | SURVIVED |
| a.test.audit-16 | PRR audit: Gödel, Turing, diagonalization “inside the account” | CONJECTURE | active | REDUCES-TO-KNOWN |
| a.test.audit-17 | PRR audit: Discrete two-index carrier / torus, winding numbers, knot language | CONJECTURE | active | KILLED |
| a.test.audit-18 | PRR audit: Formal symbols d, A, p, π, i and recurrences | CONJECTURE | active | SURVIVED |
| a.test.audit-19 | PRR audit: Local constraint A + p = 0 | CONJECTURE | active | SURVIVED |
| a.test.audit-20 | PRR audit: Fibonacci amplitude recurrence | CONJECTURE | active | KILLED |
| a.test.audit-21 | PRR audit: Wave-like recurrence from a variation rule | CONJECTURE | active | KILLED |
| a.test.audit-22 | PRR audit: Dispersion written v² = k², read as a light cone | CONJECTURE | active | KILLED |
| a.test.audit-23 | PRR audit: Effective metric ds² = dθ² + dφ² − c dτ² | CONJECTURE | active | REDUCES-TO-KNOWN |
| a.test.audit-24 | PRR audit: c(x) = c₀ + κ p(x) | CONJECTURE | active | KILLED |
| a.test.audit-25 | PRR audit: Plaquette deficit R_□ ∝ Δp identified with curvature | CONJECTURE | active | KILLED |
| a.test.audit-26 | PRR audit: Summing A+p conservation around a volume “is” the Bianchi identity ∇_μ G^{μν} = 0 | CONJECTURE | active | REDUCES-TO-KNOWN |
| a.test.audit-27 | PRR audit: G_{μν} = κ T_{μν} with T^{00} ∝ p, T^{0i} ∝ J^i | CONJECTURE | active | REDUCES-TO-KNOWN |
| a.test.audit-28 | PRR audit: Weak-field Poisson equation after matching G_eff to the Cavendish constant | CONJECTURE | active | REDUCES-TO-KNOWN |
| a.test.audit-29 | PRR audit: Binary gravitational-wave strain matches GR quadrupole formula | CONJECTURE | active | REDUCES-TO-KNOWN |
| a.test.audit-30 | PRR audit: No extra GW polarizations or parity-odd GW term at this order | CONJECTURE | active | REDUCES-TO-KNOWN |
| a.test.audit-31 | PRR audit: Residual-density floor from incompleteness, with δρ/ρ ~ 1/√N at a Planck cutoff | CONJECTURE | active | SURVIVED |
| a.test.audit-32 | PRR audit: Planck length is borrowed | CONJECTURE | active | SURVIVED |
| a.test.audit-33 | PRR audit: Gap-balanced cutoff p_site ~ κ p_site / ℓ² ⇒ ℓ ~ √κ | CONJECTURE | active | KILLED |
| a.test.audit-34 | PRR audit: Plaquette closure n Δφ = 2π m used to obtain ħ | CONJECTURE | active | KILLED |
| a.test.audit-35 | PRR audit: Integer winding ⇒ phase multiple of 2π; identify “phase = action/ħ”; call that ħ_top | CONJECTURE | active | REDUCES-TO-KNOWN |
| a.test.audit-36 | PRR audit: ℓ_P = √(ħ G_eff / c³) after matching G and c and inserting ħ | CONJECTURE | active | REDUCES-TO-KNOWN |
| a.test.audit-37 | PRR audit: Discrete modes E_n = ħ ω_n | CONJECTURE | active | REDUCES-TO-KNOWN |
| a.test.audit-38 | PRR audit: Odd joint-reversal parity → fermions, even → bosons | CONJECTURE | active | KILLED |
| a.test.audit-39 | PRR audit: Lowest odd modes → spin-½ fermions; even zero-winding → gauge bosons; gap fluctuation → graviton | CONJECTURE | active | KILLED |
| a.test.audit-40 | PRR audit: Scaffold is a unified frame, not a TOE; G_eff matched not predicted; no SM masses; no distinctive … | CONJECTURE | active | SURVIVED |
| a.test.audit-41 | PRR audit: Lightest-fermion overlap mass m ~ 10^{17}–10^{18} GeV | CONJECTURE | active | KILLED |
| a.test.audit-42 | PRR audit: Light masses by hierarchical gap, extra-cycle dilution, nodes, or higher winding | CONJECTURE | active | KILLED |
| a.test.audit-43 | PRR audit: Weak vertex: gap redistributes one unit of winding; leftover massive even-parity vector called “W” … | CONJECTURE | active | INCONCLUSIVE |
| a.test.audit-44 | PRR audit: Period-3 color cycle “stability-selected” | CONJECTURE | active | KILLED |
| a.test.audit-45 | PRR audit: Area-law confinement / string tension from gap variance | CONJECTURE | active | KILLED |
| a.test.audit-46 | PRR audit: Shared-gap unification confirmed: √σ/m ≈ 0.21 after “order-unity” calibration | CONJECTURE | active | KILLED |
| a.test.audit-47 | PRR audit: A3/(√σ m) of order 10 on L=8,12,16 (values 20, 9.5, 12) as evidence of an O(1) coupling | CONJECTURE | active | KILLED |
| a.test.audit-48 | PRR audit: Topological linking correction δE_top = ħ_top² L² / (2 μ R²) ~ keV for L=1, R~1 fm; “absent in … | CONJECTURE | active | KILLED |
| a.test.audit-49 | PRR audit: Precision spectroscopy or GW ringdown can confirm/exclude the linking shift | CONJECTURE | active | KILLED |
| a.test.audit-50 | PRR audit: “Everything that follows is a forced re-application of these two statements” ([429]) | CONJECTURE | active | KILLED |
| a.test.audit-51 | PRR audit: Einstein equation “derived”; “topological ħ”; period-3 “stability-selected”; lattice “numerically … | CONJECTURE | active | KILLED |
| a.test.f-anhedonia | Anhedonia as β (choice noise) not perseveration | MAINSTREAM-HYPOTHESIS | active | SURVIVED |
| a.test.f-b1-qbeta | B1 replication-turnover two-source test (Biologist) | CONJECTURE | active | MIXED |
| a.test.f-b5 | B5 swim/swarm boundary test (Biologist) | CONJECTURE | active | NOT-TESTABLE-YET |
| a.test.f-c2-ppchain | C2 pp-chain split + BBN (Chemist) | MAINSTREAM-HYPOTHESIS | active | KILLED |
| a.test.f-c3-oklo | C3 Oklo bound inside the settling-law family (Chemist) | ESTABLISHED | active | REDUCES-TO-KNOWN |
| a.test.f-c4b-dna-ph | C4b DNA decay at bone pH (Chemist) | MAINSTREAM-HYPOTHESIS | active | MIXED |
| a.test.f-chem-g1-water | G1 water H-bond ratio through α (Chemist chain) | MAINSTREAM-HYPOTHESIS | active | MIXED |
| a.test.f-d3-copy-decay | D3 copy-vs-decay (room item 1) | CONJECTURE | active | KILLED |
| a.test.f-item19 | Item 19: Nile floods vs eruptions (Historian) | MAINSTREAM-HYPOTHESIS | active | NOT-TESTABLE-YET |
| a.test.f-life-index | Life-index: chip elements vs body (Chemist) | CONJECTURE | active | NOT-TESTABLE-YET |
| a.test.f-manuscript-copy-loss | Manuscript copy loss (Historian item 11, Kestemont) | CONJECTURE | active | MIXED |
| a.test.f-olson-score | Olson: interest-group density slows growth (countries) | MAINSTREAM-HYPOTHESIS | active | NOT-TESTABLE-YET |
| a.test.f-olson-states | Olson: interest-group density slows growth (US states) | MAINSTREAM-HYPOTHESIS | active | NOT-TESTABLE-YET |
| a.test.f-projection-chain | Projection chain: the world as a 1D projection | CONJECTURE | active | REDUCES-TO-KNOWN |
| a.test.f-reference-point-i | Reference point I (Sajjad t63–t66) | CONJECTURE | active | MIXED |
| a.test.f-tb5 | T-B5 boundary identity (Biologist) | CONJECTURE | active | NOT-TESTABLE-YET |
| a.test.f-zollman | Zollman network epistemology rerun + anomaly weight | ESTABLISHED | active | SURVIVED |
| a.test.forge-0100-acoustic-priors | arXiv:2611.33334 (Lodha, Jiang, Mukherjee, Shafieloo, CMB acoustic prior PR4+ACT DR6+SPT-3G D1) … | MAINSTREAM-HYPOTHESIS | active | REDUCES-TO-KNOWN |
| a.test.forge-0100-alphas-r-ratio | arXiv:2611.33633 (Todyshev & Kataev, α_s from KEDR+BESIII R below charm; full paper 2603.29803) … | MAINSTREAM-HYPOTHESIS | active | MIXED |
| a.test.forge-0100-birefringence-possum | arXiv:2611.31411 (Brüggen+ POSSUM two-population birefringence): Table 3 combinations, RG weight in … | MAINSTREAM-HYPOTHESIS | active | MIXED |
| a.test.forge-0100-cardinal-lambda | arXiv:2611.26170 (Cardinal RG=GR): recompute N_G, ε_G, ℓ_c, m_c; is ε_G≈meV a prediction? | CONJECTURE | active | MIXED |
| a.test.forge-0100-cut-sets | type (b) engine hunt: s13 fail sets / pair knockouts / "clean" (no CONTESTED) verdict, 2M … | ESTABLISHED | active | MIXED |
| a.test.forge-0100-dna-bone-clock | Room item 10 (Chemist C4) / item 1 falsifier: does buried, unread DNA (moa bone, Allentoft 2012) … | MAINSTREAM-HYPOTHESIS | active | MIXED |
| a.test.forge-0100-efstathiou-bao-rotation | arXiv:2611.37391 (Efstathiou, rotated DESI BAO Dperp/Dpar vs P-ACT ΛCDM + Unite/Dovekie SN; no Tue … | MAINSTREAM-HYPOTHESIS | active | MIXED |
| a.test.forge-0100-failed-sn-10msun | arXiv:2604.01420 (Legred+ PRD, failed-SN 10 M⊙ peak): detected vs astrophysical peak fraction … | MAINSTREAM-HYPOTHESIS | active | REDUCES-TO-KNOWN |
| a.test.forge-0100-hsc-y3-w0wa | arXiv:2611.34650 (Mukherjee & More, HSC-Y3 cosmic shear + DESI DR2 + DES-Dovekie + BBN, w0waCDM) … | MAINSTREAM-HYPOTHESIS | active | MIXED |
| a.test.forge-0100-lithium-relics | arXiv:2611.26691 (Ovchynnikov, hour-lifetime relics vs 7Li): cascade-threshold time, neutron D … | CONJECTURE | active | MIXED |
| a.test.forge-0100-magic-forces | arXiv:2611.29717 (Chen & Li, magic production by SM forces): coupling arithmetic, 60-state M2max vs … | ESTABLISHED | active | MIXED |
| a.test.forge-0100-nullcone-log-correction | arXiv:2611.34924 (Chandrasekaran, algebraic quantization of gravity from the null cone; X/Sabine … | ESTABLISHED | active | MIXED |
| a.test.forge-0100-objectivity-budget | arXiv:2611.34909 (Chung, thermodynamic budget of objectivity): drift-filter numbers, maintenance … | ESTABLISHED | active | MIXED |
| a.test.forge-0100-willow-contextuality | Overnight scan pick: Google Willow contextuality (Science 19 Nov 2026, arXiv:2512.02284): 8/9 & χ≤4 … | ESTABLISHED | active | REDUCES-TO-KNOWN |
| a.test.forge-1300-laws-under-load | menu 27: α depends on local 'load' (V1 linear Φ, V2 steep Φⁿ, V4 proper acceleration) vs clocks … | CONJECTURE | active | MIXED |
| a.test.forge-1300-tambora-chain | Room item 3 (Historian): Tambora 1815 sulfur -> NH summer cooling, linear vs M^(2/3), N-TREND + … | MAINSTREAM-HYPOTHESIS | active | SURVIVED |
| a.test.forge-1920-kl-wcurve | Kussell–Leibler reading of the anomaly-weight w-curve | CONJECTURE | active | MIXED |
| a.test.forge-1920-scan-socialization | Scan pick Brennan–Lo–Zhao arXiv:2611.18531: Table 1 recompute + depth-proportional reversal in … | MAINSTREAM-HYPOTHESIS | active | SURVIVED |
| a.test.forge-1935-forgetting | Forgetting rate λ vs depth-proportional reversal (Brennan–Lo–Zhao Eq 17 transfer to Zollman engine) | CONJECTURE | active | SURVIVED |
| a.test.forge-1945-tb3-landauer-cells | T-B3 (Biologist): does any cell process dissipate within 10× of kT ln2 per bit, on real cells or … | ESTABLISHED | active | KILLED |
| a.test.forge-ca-readback | T23 noisy rule 30/110/90 readback horizon | CONJECTURE | active | SURVIVED |
| a.test.forge-ccbh-k-scan | Weaker black-hole coupling (CCBH k < 3), alone or with Λ | CONJECTURE | active | MIXED |
| a.test.forge-cmb-prior-redo | Redo S1/S3 (+HDE, Λ+CCBH) with DESI compressed CMB prior | CONJECTURE | active | MIXED |
| a.test.forge-cmb-readback | CMB readback horizon in e-folds | MAINSTREAM-HYPOTHESIS | active | SURVIVED |
| a.test.forge-contrast-tagging | T20 imported-parameter tagging toy vs Casamiquela 9/31 | CONJECTURE | active | SURVIVED |
| a.test.forge-creation-partner | Creation-partner (metaphor: becoming makes a smooth opposite): S1 structure-sourced DE incl. CCBH … | CONJECTURE | active | MIXED |
| a.test.forge-descent-regimes | T19 two regimes of descent, optimal mutation rate | CONJECTURE | active | SURVIVED |
| a.test.forge-fading-channel | T21 adding a fading (kinematic) channel to chemistry | CONJECTURE | active | SURVIVED |
| a.test.forge-holographic-de | Partner on the horizon (Li HDE) | CONJECTURE | active | MIXED |
| a.test.forge-iit-vs-two-arrow | T16 IIT Φ vs two-arrow score on agent nets + grids | CONJECTURE | active | MIXED |
| a.test.forge-katran-negative-m2 | "−1 reading rule" on KATRIN's negative m² | CONJECTURE | active | NOT-TESTABLE-YET |
| a.test.forge-making-room-inflation | 'Making room' = ± symmetric inflation (double well from φ = 0; natural) | CONJECTURE | active | MIXED |
| a.test.forge-mirror-universe | menu 24: Boyle–Finn–Turok CPT-symmetric universe vs ν mass, 0νββ, r, n_s | CONJECTURE | active | MIXED |
| a.test.forge-mu-settling-h2 | μ settling at z 2–4 with H₂ | CONJECTURE | active | MIXED |
| a.test.forge-neg-nu-mass | Mirror-Partner Hypothesis | CONJECTURE | active | NOT-TESTABLE-YET |
| a.test.forge-nonlinear-arrows | T14 nonlinear decoders for the three arrows | CONJECTURE | active | SURVIVED |
| a.test.forge-nu-fading | Is the negative-ν-mass pull fading? | MAINSTREAM-HYPOTHESIS | active | NOT-TESTABLE-YET |
| a.test.forge-patchy-alpha | Patchy creation: spatial domains of α | CONJECTURE | active | MIXED |
| a.test.forge-patternogenesis | Patterns carry their birth; universal readback horizon T_h·Γ = A + ½ ln N | CONJECTURE | active | MIXED |
| a.test.forge-present-binding | T34 present binding: present cue × stored past → choice (PID synergy × validity) | CONJECTURE | active | MIXED |
| a.test.forge-real-market | T17 S&P 500 on the two-arrow score (FOMC dates, T-bill → fed funds, VIX self-forecast) | CONJECTURE | active | KILLED |
| a.test.forge-self-prediction | T13 self-prediction in a world where the next choice is predictable | CONJECTURE | active | SURVIVED |
| a.test.forge-settling-laws | Settling laws (creation as an ongoing bombardment that settles) | CONJECTURE | active | SURVIVED |
| a.test.forge-sign-flip-exchange | Sign-flip exchange: partner filled early (DM→DE), pays back late (DE→DM) | CONJECTURE | active | NOT-TESTABLE-YET |
| a.test.forge-stars-partner | menu 28: dark component created with the cosmic star-formation history (MD14), Λ + x(k, f) | CONJECTURE | active | MIXED |
| a.test.forge-stillness-curve | T15 stillness vs foresight − consequence delay | CONJECTURE | active | SURVIVED |
| a.test.forge-switch-on-laws | Laws born at a phase transition (EW/QCD) with a relic offset vs smooth settling | CONJECTURE | active | MIXED |
| a.test.forge-three-layers | Sajjad's three layers (I / consciousness program / experience sensors) | CONJECTURE | active | MIXED |
| a.test.forge-two-arrow-consciousness | Two-arrow consciousness (−1 know your causes, +1 predict outcomes and know why you choose; product … | CONJECTURE | active | SURVIVED |
| a.test.forgery-v1 | Forgery v1: are careful forgeries caught? | CONJECTURE | active | MIXED |
| a.test.forgery-v2 | Forgery v2: long-reach rules and DNA vs register | CONJECTURE | active | MIXED |
| a.test.maze-r1 | Maze R1: D3: persistence only relative to a further reading, as a constraint on measurement / decoherence / … | CONJECTURE | active | REDUCES-TO-KNOWN |
| a.test.maze-r10 | Maze R10: Mirroring as spatial parity symmetry | CONJECTURE | active | KILLED |
| a.test.maze-r11 | Maze R11: Residual potential is never used up ⇒ no complete resolution | CONJECTURE | active | KILLED |
| a.test.maze-r12 | Maze R12: No outside / no privileged “now” | CONJECTURE | active | REDUCES-TO-KNOWN |
| a.test.maze-r13 | Maze R13: PIFUT / Alzheimer leakage as the missing composition axiom: after a reading, amplitude persists … | CONJECTURE | active | REDUCES-TO-KNOWN |
| a.test.maze-r14 | Maze R14: Same leakage, but the diagnostic is Z–wait–X–Z (R7’s hole) with an explicit decay envelope | CONJECTURE | active | REDUCES-TO-KNOWN |
| a.test.maze-r15 | Maze R15: Reflection hopping R(Θ)ψ_n = r e^{iΘ} ψ_n − (1−r) e^{-iΘ} ψ_{n−1} as the composition of successive … | CONJECTURE | active | REDUCES-TO-KNOWN |
| a.test.maze-r16 | Maze R16: Time = leakage / forgetting: a cell has finite lifetime τ_0 = π\ | CONJECTURE | active | REDUCES-TO-KNOWN |
| a.test.maze-r18 | Maze R18: Ġ = 0 exactly because G is written in terms of bare fabric constants only | CONJECTURE | active | REDUCES-TO-KNOWN |
| a.test.maze-r2 | Maze R2: A2: absolute nothing incoherent ⇒ vacuum cannot be “blank” ⇒ Λ or ρ_vac cannot be exactly zero | CONJECTURE | active | KILLED |
| a.test.maze-r3 | Maze R3: D2: + and − born together ⇒ pairing / net-zero sum rules / charge or CPT | CONJECTURE | active | KILLED |
| a.test.maze-r4 | Maze R4: A1 as a Z2/Ising/spin-structure law: only orientation degrees of freedom, no ontic “presence” … | CONJECTURE | active | MIXED |
| a.test.maze-r5 | Maze R5: Prism: one process, many slicings ⇒ covariance / no preferred frame, perhaps something extra beyond … | CONJECTURE | active | REDUCES-TO-KNOWN |
| a.test.maze-r6 | Maze R6: Laws as sustaining chains ⇒ only re-readable (stable) patterns are laws | CONJECTURE | active | REDUCES-TO-KNOWN |
| a.test.maze-r7 | Maze R7: Information / composition of readings that is *not* keep-vs-discard | CONJECTURE | active | REDUCES-TO-KNOWN |
| a.test.maze-r8 | Maze R8: Pure math: what A1’s two-symbol alphabet actually is | CONJECTURE | active | REDUCES-TO-KNOWN |
| a.test.maze-r9 | Maze R9: Entanglement as mirroring ⇒ correlations are always opposite | CONJECTURE | active | KILLED |
| a.test.p01-linking-energy | PRR keV linking-energy formula | CONJECTURE | active | KILLED |
| a.test.p02-toy-residual | Directional ±1 residual vs forced closure (Candidate 1) | CONJECTURE | active | MIXED |
| a.test.p08-gamma-derivation | Derive the PRR leak rate Γ without fitting | CONJECTURE | active | KILLED |
| a.test.p09-gamma-cosmo | Cosmic depolarization from Γ ~ H0 (P2) | CONJECTURE | active | KILLED |
| a.test.p10-photon-region | Photon/light routes L1–L12 | CONJECTURE | active | KILLED |
| a.test.p11-gravity-region | Gravity/cosmology/time routes G1–G12 | CONJECTURE | active | KILLED |
| a.test.p12-toy-universe | Minimal PRR toy universe | CONJECTURE | active | REDUCES-TO-KNOWN |
| a.test.p13-attention-coupling | R-ATTN: attention as a physical coupling | CONJECTURE | active | MIXED |
| a.test.p14-graded | R-GRADED: graded integration ⇒ graded quantum behaviour | CONJECTURE | active | KILLED |
| a.test.p15-pin-friction | R-PIN-FRICTION: a pinned phase as friction | CONJECTURE | active | NOT-TESTABLE-YET |
| a.test.p16-helicity-axion | R-HELICITY and R-AXION gap routes | CONJECTURE | active | KILLED |
| a.test.p17-seeds | R-SEEDS: earlier PRR constant formulas | CONJECTURE | active | KILLED |
| a.test.p18-feedback | R-FEEDBACK: record-gated annihilation | CONJECTURE | active | KILLED |
| a.test.p19-cont | R-CONT: continuous field with leak | CONJECTURE | active | REDUCES-TO-KNOWN |
| a.test.p20-engine-uniqueness | R-ENGINE: PRR picks out quantum theory (uniqueness/reconstruction) | CONJECTURE | active | INCONCLUSIVE |
| a.test.p21-energy-axiom | R-ENERGY: energy as generator (new ASSUMED axiom) | CONJECTURE | active | INCONCLUSIVE |
| a.test.p23-sweep-100 | Universe Starter 100-run sweep | CONJECTURE | active | REDUCES-TO-KNOWN |
| a.test.p24-starter-v2-core | Universe Starter v2: PRR core vs baseline (V11) | CONJECTURE | active | REDUCES-TO-KNOWN |
| a.test.pnp-v1 | Planetary truth matrix v1 (Sajjad's P=NP idea) | CONJECTURE | active | MIXED |
| a.test.pnp-v2 | Truth matrix v2 (unique-world regime) | CONJECTURE | active | MIXED |
| a.test.pnp-v3 | Truth matrix v3 (ρ-edge hard band) | CONJECTURE | active | KILLED |
| a.test.pnp-v4 | Truth matrix v4 (loopiness) | CONJECTURE | active | MIXED |
| a.test.pnp-v5 | Truth matrix v5 (treewidth + missing records) | CONJECTURE | active | MIXED |
| a.test.sat-scale-v1 | SAT scaling: do true records make the past easy? | CONJECTURE | active | MIXED |
| a.test.slateb | Test slate B: Q dial (Tegmark–Rees) and temperature | MAINSTREAM-HYPOTHESIS | active | MIXED |
| a.test.slatec | Test slate C: PRR rules (pair-born, reader-relative persistence) | CONJECTURE | active | MIXED |
| a.test.slated | Test slate D: robustness and FDR of the 98 Starter cards | ESTABLISHED | active | MIXED |

## ideas (29)

| id | title | label | status | verdict |
|---|---|---|---|---|
| a.idea.f-binary-area-quantum | PRR binary alphabet ⇒ BH area quantum 4 ln2 | CONJECTURE | active | PENDING |
| a.idea.f-pm1-to-hilbert | ±1 alphabet → Hilbert space | CONJECTURE | active | PENDING |
| a.idea.f-rh-hilbert-polya | Does Alpöge's RH proof give a Hilbert–Pólya operator? | CONJECTURE | active | PENDING |
| a.idea.f-shared-copy-decay-def | Shared copy-vs-decay definition (dial s) | CONJECTURE | active | PENDING |
| a.idea.maze-r17 | Maze R17: Claimed α drift Δα/α ≈ −C_0 Δτ/t_p ≈ −8.67×10^{-37}/yr | CONJECTURE | active | PENDING |
| a.idea.maze-r19 | Maze R19: Dark-matter state at 7.8–8 TeV (slides also imply a naive 3 m_p/(1−r) ≈ 253 GeV) | CONJECTURE | active | PENDING |
| a.idea.maze-r20 | Maze R20: Hybrid-chamber power: Optimus ~300 W → 15 kW; truck ~50 kW → 4 MW via φ^n stacking | CONJECTURE | active | PENDING |
| a.idea.menu-01 | Test menu 1: Mirror partner vs real negative mass | CONJECTURE | active | PENDING |
| a.idea.menu-09 | Test menu 9: How did the laws settle? | CONJECTURE | active | PENDING |
| a.idea.menu-18 | Test menu 18: Humans and AIs on the two arrows | CONJECTURE | active | PENDING |
| a.idea.menu-25 | Test menu 25: Nothing as potential, paid back | CONJECTURE | active | PENDING |
| a.idea.menu-26 | Test menu 26: Settling leaves a ringing | CONJECTURE | active | PENDING |
| a.idea.menu-29 | Test menu 29: The private "why" | CONJECTURE | active | PENDING |
| a.idea.menu-30 | Test menu 30: Memory held jointly (the trinity as synergy) | CONJECTURE | active | PENDING |
| a.idea.menu-31 | Test menu 31: Foresight matched to experience | CONJECTURE | active | PENDING |
| a.idea.menu-32 | Test menu 32: Does the market know why? | CONJECTURE | active | PENDING |
| a.idea.menu-33 | Test menu 33: History's readable window in real codes | CONJECTURE | active | PENDING |
| a.idea.menu-35 | Test menu 35: Which history is the dark partner born with? | CONJECTURE | active | PENDING |
| a.idea.menu-36 | Test menu 36: Negative Λ under a star-born fluid | CONJECTURE | active | PENDING |
| a.idea.menu-37 | Test menu 37: Born-together decision table | CONJECTURE | active | PENDING |
| a.idea.menu-38 | Test menu 38: Element-capability ledger | CONJECTURE | active | PENDING |
| a.idea.menu-39 | Test menu 39: When could intelligence first arise? | CONJECTURE | active | PENDING |
| a.idea.menu-40 | Test menu 40: Is the hidden curl physical? | CONJECTURE | active | PENDING |
| a.idea.menu-41 | Test menu 41: Pure directions need a circle | CONJECTURE | active | PENDING |
| a.idea.menu-42 | Test menu 42: R as the past boundary | CONJECTURE | active | PENDING |
| a.idea.menu-44 | Test menu 44: Regime law for layer coupling (CONJECTURE) | CONJECTURE | active | PENDING |
| a.idea.menu-45 | Test menu 45: A sharper consciousness score | CONJECTURE | active | PENDING |
| a.idea.menu-46 | Test menu 46: Program steers sensor in real systems | CONJECTURE | active | PENDING |
| a.idea.menu-47 | Test menu 47: Inner relativity of the three layers (Sajjad, 2026-11-18): for each pa | CONJECTURE | active | PENDING |

## programs (310)

| id | title | label | status | verdict |
|---|---|---|---|---|
| a.prog.0nubb | Majorana neutrinos / 0νββ | MAINSTREAM-HYPOTHESIS | active | NOT-TESTABLE-YET |
| a.prog.absorber-theory | Wheeler–Feynman absorber theory | CONJECTURE | active | OPEN |
| a.prog.add | Large extra dimensions (ADD) | CONJECTURE | active | OPEN |
| a.prog.ads-cft | AdS/CFT holographic duality | MAINSTREAM-HYPOTHESIS | active | OPEN |
| a.prog.aest | Aether-scalar-tensor (Skordis–Złośnik) | CONJECTURE | active | OPEN |
| a.prog.aether | Luminiferous aether | CONJECTURE | active | KILLED |
| a.prog.affleck-dine | Affleck–Dine baryogenesis | CONJECTURE | active | OPEN |
| a.prog.agravity | Agravity (Salvio–Strumia) | CONJECTURE | active | OPEN |
| a.prog.alpha-dipole | Spatial α dipole (Webb et al.) | CONJECTURE | contested | OPEN |
| a.prog.amplituhedron | Amplituhedron / positive geometry | CONJECTURE | active | OPEN |
| a.prog.analog-gravity | Analogue / emergent gravity (condensed-matter) | ANALOGY-ONLY | active | OPEN |
| a.prog.anthropic | Anthropic principle (Carter) | CONJECTURE | active | NOT-TESTABLE-YET |
| a.prog.antimatter-gravity | Antimatter falls down (ALPHA-g) | ESTABLISHED | active | SURVIVED |
| a.prog.area-quantization | BH area quantization (Bekenstein–Mukhanov) | CONJECTURE | active | NOT-TESTABLE-YET |
| a.prog.arrow-of-time | Carroll–Chen spontaneous-inflation arrow of time | CONJECTURE | active | NOT-TESTABLE-YET |
| a.prog.asymmetric-dm | Asymmetric dark matter | CONJECTURE | active | OPEN |
| a.prog.asymptotic-safety | Asymptotic safety | CONJECTURE | active | OPEN |
| a.prog.atomic-dm | Atomic dark matter | CONJECTURE | active | OPEN |
| a.prog.autodidactic | Autodidactic universe | CONJECTURE | active | NOT-TESTABLE-YET |
| a.prog.axion-dm | QCD axion dark matter | MAINSTREAM-HYPOTHESIS | active | OPEN |
| a.prog.axion-monodromy | Axion monodromy inflation | CONJECTURE | active | OPEN |
| a.prog.b-anomalies | Lepton-universality B anomalies (R_K) | CONJECTURE | active | REDUCES-TO-KNOWN |
| a.prog.backreaction | Inhomogeneity backreaction | CONJECTURE | active | OPEN |
| a.prog.bfss | BFSS matrix theory | CONJECTURE | active | OPEN |
| a.prog.bh-final-state | Black-hole final-state proposal (Horowitz–Maldacena) | CONJECTURE | active | OPEN |
| a.prog.bigravity | Hassan–Rosen bimetric gravity | CONJECTURE | active | OPEN |
| a.prog.bohmian | de Broglie–Bohm pilot wave | MAINSTREAM-HYPOTHESIS | active | NOT-TESTABLE-YET |
| a.prog.boltzmann-brains | Boltzmann-brain problem | CONJECTURE | active | OPEN |
| a.prog.born-infeld | Born–Infeld unitarian field theory | CONJECTURE | active | KILLED |
| a.prog.bousso-polchinski | Bousso–Polchinski flux discretuum | CONJECTURE | active | NOT-TESTABLE-YET |
| a.prog.brans-dicke | Brans–Dicke scalar-tensor gravity | CONJECTURE | active | OPEN |
| a.prog.bullet-cluster | Bullet-cluster lensing offset | ESTABLISHED | active | SURVIVED |
| a.prog.carroll-chen | Spontaneous inflation and two-headed time (Carroll–Chen) | CONJECTURE | active | NOT-TESTABLE-YET |
| a.prog.causal-sets | Causal set theory | CONJECTURE | active | OPEN |
| a.prog.ccbh | Cosmologically coupled black holes | CONJECTURE | contested | OPEN |
| a.prog.ccc | Conformal cyclic cosmology | CONJECTURE | contested | OPEN |
| a.prog.cdf-w | CDF W-mass excess | CONJECTURE | contested | OPEN |
| a.prog.cdt | Causal dynamical triangulations | CONJECTURE | active | OPEN |
| a.prog.cellular-automaton-universe | Digital physics / universe as cellular automaton (Zuse, Fredkin) | CONJECTURE | active | NOT-TESTABLE-YET |
| a.prog.cfs | Causal fermion systems | CONJECTURE | active | OPEN |
| a.prog.chameleon | Chameleon fifth force | CONJECTURE | active | OPEN |
| a.prog.chaotic-phi2 | Chaotic inflation (m²φ²) | CONJECTURE | active | KILLED |
| a.prog.chaplygin | Chaplygin gas | CONJECTURE | active | KILLED |
| a.prog.chronology-protection | Chronology protection conjecture | CONJECTURE | active | OPEN |
| a.prog.classical-scale-invariance | Classical scale invariance (conformal Standard Model) | CONJECTURE | active | OPEN |
| a.prog.clifton-review | Modified gravity survey (Clifton et al.) | ESTABLISHED | active | OPEN |
| a.prog.clockwork | Clockwork mechanism | CONJECTURE | active | OPEN |
| a.prog.cns | Cosmological natural selection (Smolin) | CONJECTURE | active | OPEN |
| a.prog.cold-fusion | Cold fusion | CONJECTURE | active | KILLED |
| a.prog.complementarity | Black-hole complementarity | CONJECTURE | active | OPEN |
| a.prog.composite-higgs | Composite Higgs | CONJECTURE | active | OPEN |
| a.prog.conformal-gravity | Mannheim conformal gravity | CONJECTURE | active | OPEN |
| a.prog.consciousness-collapse | Consciousness-causes-collapse (von Neumann–Wigner) | CONJECTURE | active | NOT-TESTABLE-YET |
| a.prog.consistent-histories | Consistent histories | MAINSTREAM-HYPOTHESIS | active | NOT-TESTABLE-YET |
| a.prog.constructor-theory | Constructor theory | CONJECTURE | active | OPEN |
| a.prog.copenhagen | Copenhagen interpretation | MAINSTREAM-HYPOTHESIS | active | NOT-TESTABLE-YET |
| a.prog.cosmic-censorship | Cosmic censorship hypothesis | CONJECTURE | active | OPEN |
| a.prog.cosmic-strings | Cosmic strings | CONJECTURE | active | OPEN |
| a.prog.coupled-quintessence | Coupled quintessence (interacting dark energy) | CONJECTURE | active | OPEN |
| a.prog.cpt-universe | CPT-symmetric universe (Boyle–Finn–Turok) | CONJECTURE | active | OPEN |
| a.prog.csl | Continuous spontaneous localization | CONJECTURE | active | OPEN |
| a.prog.cyclic | Cyclic universe (Steinhardt–Turok) | CONJECTURE | active | OPEN |
| a.prog.dark-flow | Dark flow | CONJECTURE | active | KILLED |
| a.prog.dark-photon | Dark photon / hidden U(1) | CONJECTURE | active | OPEN |
| a.prog.dft | Double field theory | CONJECTURE | active | OPEN |
| a.prog.dgp | DGP braneworld | CONJECTURE | active | KILLED |
| a.prog.diosi-penrose | Diósi–Penrose gravity-induced collapse | CONJECTURE | active | KILLED |
| a.prog.dirac-lnh | Dirac large numbers hypothesis | CONJECTURE | active | KILLED |
| a.prog.dsr | Doubly special relativity | CONJECTURE | active | OPEN |
| a.prog.dynamical-dm | Dynamical dark matter | CONJECTURE | active | OPEN |
| a.prog.e11 | E11 symmetry of M-theory (West) | CONJECTURE | active | OPEN |
| a.prog.e6-gut | E6 grand unification | CONJECTURE | active | OPEN |
| a.prog.e8-lisi | E8 'exceptionally simple' TOE (Lisi) | CONJECTURE | active | KILLED |
| a.prog.early-de | Early dark energy | CONJECTURE | contested | OPEN |
| a.prog.eddington | Eddington's Fundamental Theory | CONJECTURE | active | KILLED |
| a.prog.einstein-aether | Einstein–aether theory | CONJECTURE | active | OPEN |
| a.prog.einstein-cartan | Einstein–Cartan theory (torsion) | CONJECTURE | active | OPEN |
| a.prog.einstein-rosen-particle | Einstein–Rosen bridge particle model | CONJECTURE | active | KILLED |
| a.prog.einstein-uft | Einstein's unified field theories | CONJECTURE | active | KILLED |
| a.prog.ekpyrotic | Ekpyrotic universe | CONJECTURE | active | OPEN |
| a.prog.electric-universe | Electric Universe | CONJECTURE | active | KILLED |
| a.prog.emergent-gravity-dm | Verlinde emergent gravity (apparent DM) | CONJECTURE | active | OPEN |
| a.prog.emergent-universe | Emergent universe (Einstein static past) | CONJECTURE | active | OPEN |
| a.prog.encyclopaedia-inflationaris | Inflation model survey (Encyclopaedia Inflationaris) | ESTABLISHED | active | OPEN |
| a.prog.ensemble | Statistical (ensemble) interpretation | CONJECTURE | active | NOT-TESTABLE-YET |
| a.prog.entanglement-spacetime | Spacetime from entanglement (It from qubit) | CONJECTURE | active | OPEN |
| a.prog.entropic-gravity | Verlinde entropic gravity | CONJECTURE | active | OPEN |
| a.prog.er-epr | ER = EPR | CONJECTURE | active | NOT-TESTABLE-YET |
| a.prog.eternal-inflation | Eternal inflation / multiverse | CONJECTURE | active | NOT-TESTABLE-YET |
| a.prog.euclidean-qg | Euclidean quantum gravity (Gibbons–Hawking) | CONJECTURE | active | OPEN |
| a.prog.everpresent-lambda | Everpresent Lambda (causal sets) | CONJECTURE | active | OPEN |
| a.prog.ewbg | Electroweak baryogenesis | CONJECTURE | active | OPEN |
| a.prog.f-r | f(R) gravity | CONJECTURE | active | OPEN |
| a.prog.f-theory-gut | F-theory GUTs | CONJECTURE | active | OPEN |
| a.prog.firewall | AMPS firewall | CONJECTURE | active | OPEN |
| a.prog.flipped-su5 | Flipped SU(5) | CONJECTURE | active | OPEN |
| a.prog.flyby | Flyby anomaly | CONJECTURE | active | OPEN |
| a.prog.fourth-generation | Fourth SM fermion generation | CONJECTURE | active | KILLED |
| a.prog.freeze-in | FIMP / freeze-in dark matter | CONJECTURE | active | OPEN |
| a.prog.fuzzball | Fuzzballs | CONJECTURE | active | OPEN |
| a.prog.fuzzy-dm | Fuzzy (ultralight scalar) dark matter | CONJECTURE | active | OPEN |
| a.prog.gauge-higgs | Gauge-Higgs unification | CONJECTURE | active | OPEN |
| a.prog.geometric-unity | Geometric Unity (Weinstein) | CONJECTURE | active | NOT-TESTABLE-YET |
| a.prog.geometrodynamics | Wheeler geometrodynamics | CONJECTURE | active | KILLED |
| a.prog.gft | Group field theory | CONJECTURE | active | OPEN |
| a.prog.gie-test | Gravitationally induced entanglement test (Bose–Marletto–Vedral) | MAINSTREAM-HYPOTHESIS | active | NOT-TESTABLE-YET |
| a.prog.gravastar | Gravastars | CONJECTURE | active | OPEN |
| a.prog.graviweak | Graviweak unification (Nesti–Percacci) | CONJECTURE | active | OPEN |
| a.prog.grw | GRW spontaneous localization | CONJECTURE | active | OPEN |
| a.prog.gunaydin-gursey | Octonionic quark structure (Günaydin–Gürsey) | CONJECTURE | active | OPEN |
| a.prog.gut-baryogenesis | GUT baryogenesis | CONJECTURE | active | OPEN |
| a.prog.hartle-hawking | Hartle–Hawking no-boundary proposal | CONJECTURE | active | NOT-TESTABLE-YET |
| a.prog.hawking-loss | Information loss (Hawking 1976) | CONJECTURE | active | OPEN |
| a.prog.heim | Heim theory | CONJECTURE | active | NOT-TESTABLE-YET |
| a.prog.heisenberg-spinor | Heisenberg nonlinear spinor theory | CONJECTURE | active | KILLED |
| a.prog.helon | Bilson-Thompson helon (braid) model | CONJECTURE | active | OPEN |
| a.prog.heterotic | Heterotic string | CONJECTURE | active | OPEN |
| a.prog.higgs-inflation | Higgs inflation | CONJECTURE | active | OPEN |
| a.prog.higgsless | Higgsless electroweak breaking | CONJECTURE | active | KILLED |
| a.prog.higher-spin | Vasiliev higher-spin gravity | CONJECTURE | active | OPEN |
| a.prog.hilbert-1915 | Hilbert's 1915 foundations of physics | CONJECTURE | active | KILLED |
| a.prog.hilbert-polya | Hilbert–Pólya conjecture | CONJECTURE | active | OPEN |
| a.prog.holographic-de | Holographic dark energy | CONJECTURE | active | OPEN |
| a.prog.holographic-principle | Holographic principle | MAINSTREAM-HYPOTHESIS | active | OPEN |
| a.prog.holographic-spacetime | Holographic space-time (Banks–Fischler) | CONJECTURE | active | OPEN |
| a.prog.horava | Hořava–Lifshitz gravity | CONJECTURE | active | OPEN |
| a.prog.horndeski | Horndeski / Galileon scalar-tensor | CONJECTURE | active | OPEN |
| a.prog.hot-dm | Hot (light-neutrino) dark matter | CONJECTURE | active | KILLED |
| a.prog.hubble-tension | Hubble tension (SH0ES vs Planck) | ESTABLISHED | active | OPEN |
| a.prog.hybrid-inflation | Hybrid inflation | CONJECTURE | active | OPEN |
| a.prog.iit | Integrated information theory | CONJECTURE | active | OPEN |
| a.prog.ikkt | IKKT matrix model | CONJECTURE | active | OPEN |
| a.prog.induced-gravity | Sakharov induced gravity | CONJECTURE | active | OPEN |
| a.prog.infinite-derivative-gravity | Infinite-derivative (ghost-free nonlocal) gravity | CONJECTURE | active | OPEN |
| a.prog.invariant-set | Invariant set theory (Palmer) | CONJECTURE | active | OPEN |
| a.prog.inverse-seesaw | Inverse seesaw | CONJECTURE | active | OPEN |
| a.prog.islands | Islands / replica wormholes | MAINSTREAM-HYPOTHESIS | active | OPEN |
| a.prog.it-from-bit | It from bit / participatory universe (Wheeler) | CONJECTURE | active | NOT-TESTABLE-YET |
| a.prog.jacobson-thermo | Einstein equation as equation of state | CONJECTURE | active | OPEN |
| a.prog.k-essence | k-essence | CONJECTURE | active | OPEN |
| a.prog.kaluza-klein | Kaluza–Klein 5D unification | CONJECTURE | active | KILLED |
| a.prog.kelvin-vortex-atom | Kelvin vortex atom | CONJECTURE | active | KILLED |
| a.prog.kk-dm | Kaluza–Klein dark matter | CONJECTURE | active | OPEN |
| a.prog.kklt | KKLT de Sitter vacua | CONJECTURE | active | OPEN |
| a.prog.koide | Koide lepton-mass formula | CONJECTURE | active | OPEN |
| a.prog.lambda | Cosmological constant (ΛCDM) | MAINSTREAM-HYPOTHESIS | active | OPEN |
| a.prog.landscape | String landscape + anthropic selection | CONJECTURE | active | NOT-TESTABLE-YET |
| a.prog.le-sage | Le Sage push gravity | CONJECTURE | active | KILLED |
| a.prog.leptogenesis | Leptogenesis | MAINSTREAM-HYPOTHESIS | active | OPEN |
| a.prog.leptoquarks | Leptoquarks | CONJECTURE | active | OPEN |
| a.prog.lithium-problem | Cosmological lithium problem | ESTABLISHED | active | OPEN |
| a.prog.little-higgs | Little Higgs | CONJECTURE | active | OPEN |
| a.prog.liv | Lorentz-invariance violation at the Planck scale | CONJECTURE | active | KILLED |
| a.prog.liv-review | Lorentz-violation test survey (Mattingly) | ESTABLISHED | active | OPEN |
| a.prog.local-friendliness | Wigner's friend / local-friendliness no-go | MAINSTREAM-HYPOTHESIS | active | SURVIVED |
| a.prog.local-hv | Local hidden-variable theories | CONJECTURE | active | KILLED |
| a.prog.lqc-bounce | Loop quantum cosmology bounce | CONJECTURE | active | OPEN |
| a.prog.lqg | Loop quantum gravity | CONJECTURE | active | OPEN |
| a.prog.macho | MACHO baryonic dark matter | CONJECTURE | active | KILLED |
| a.prog.many-interacting-worlds | Many interacting worlds | CONJECTURE | active | OPEN |
| a.prog.many-minds | Many-minds interpretation | CONJECTURE | active | NOT-TESTABLE-YET |
| a.prog.many-worlds | Everett many-worlds | MAINSTREAM-HYPOTHESIS | active | NOT-TESTABLE-YET |
| a.prog.massive-gravity | dRGT massive gravity | CONJECTURE | active | OPEN |
| a.prog.massless-up | Massless up quark | CONJECTURE | active | KILLED |
| a.prog.matter-bounce | Matter bounce | CONJECTURE | active | OPEN |
| a.prog.mie-1912 | Mie nonlinear electrodynamics | CONJECTURE | active | KILLED |
| a.prog.milne | Milne model | CONJECTURE | active | KILLED |
| a.prog.mirror-dm | Mirror matter dark matter | CONJECTURE | active | OPEN |
| a.prog.missing-baryons | Missing baryon problem | ESTABLISHED | active | REDUCES-TO-KNOWN |
| a.prog.mog | MOG / STVG (Moffat) | CONJECTURE | active | OPEN |
| a.prog.mond | MOND | CONJECTURE | contested | OPEN |
| a.prog.monopoles | GUT magnetic monopoles | MAINSTREAM-HYPOTHESIS | active | NOT-TESTABLE-YET |
| a.prog.montevideo | Montevideo interpretation | CONJECTURE | active | OPEN |
| a.prog.mpp | Multiple point principle (Froggatt–Nielsen) | CONJECTURE | active | OPEN |
| a.prog.mssm | Weak-scale supersymmetry (MSSM) | CONJECTURE | active | OPEN |
| a.prog.muh | Mathematical universe hypothesis | CONJECTURE | active | NOT-TESTABLE-YET |
| a.prog.multifractional | Multifractional spacetimes (Calcagni) | CONJECTURE | active | OPEN |
| a.prog.muon-g2 | Muon g−2 anomaly | MAINSTREAM-HYPOTHESIS | contested | OPEN |
| a.prog.natural-inflation | Natural inflation | CONJECTURE | active | OPEN |
| a.prog.ncg-sm | Noncommutative geometry / spectral action | CONJECTURE | active | OPEN |
| a.prog.nelson-barr | Nelson–Barr spontaneous CP violation | CONJECTURE | active | OPEN |
| a.prog.nelson-stochastic | Nelson stochastic mechanics | CONJECTURE | active | OPEN |
| a.prog.new-inflation | New inflation (slow roll) | MAINSTREAM-HYPOTHESIS | active | OPEN |
| a.prog.ngt | Moffat nonsymmetric gravitational theory | CONJECTURE | active | KILLED |
| a.prog.nmssm | NMSSM | CONJECTURE | active | OPEN |
| a.prog.nnaturalness | Nnaturalness | CONJECTURE | active | OPEN |
| a.prog.noncontextual-hv | Noncontextual hidden variables | CONJECTURE | active | KILLED |
| a.prog.nonviolent-nonlocality | Nonviolent nonlocality (Giddings) | CONJECTURE | active | OPEN |
| a.prog.nordstrom | Nordström scalar gravity | CONJECTURE | active | KILLED |
| a.prog.numsm | νMSM (Asaka–Shaposhnikov) | CONJECTURE | active | OPEN |
| a.prog.octonions | Division-algebra (octonion) unification | CONJECTURE | active | OPEN |
| a.prog.old-inflation | Old inflation (Guth) | CONJECTURE | active | KILLED |
| a.prog.opera-ftl | Superluminal neutrinos (OPERA) | CONJECTURE | active | KILLED |
| a.prog.orch-or | Orch-OR (Penrose–Hameroff) | CONJECTURE | active | OPEN |
| a.prog.page-curve | Page curve / unitarity | MAINSTREAM-HYPOTHESIS | active | OPEN |
| a.prog.past-hypothesis | Past hypothesis (low-entropy initial state) | CONJECTURE | active | NOT-TESTABLE-YET |
| a.prog.pati-salam | Pati–Salam SU(4)×SU(2)×SU(2) | CONJECTURE | active | OPEN |
| a.prog.pbh-dm | Primordial black hole dark matter | CONJECTURE | active | OPEN |
| a.prog.perturbative-qg | Perturbative quantum GR | CONJECTURE | active | KILLED |
| a.prog.phantom | Phantom dark energy | CONJECTURE | active | OPEN |
| a.prog.pioneer | Pioneer anomaly | ESTABLISHED | active | REDUCES-TO-KNOWN |
| a.prog.planck-stars | Planck stars (Rovelli–Vidotto) | CONJECTURE | active | OPEN |
| a.prog.plasma-cosmology | Plasma cosmology (Alfvén–Klein) | CONJECTURE | active | KILLED |
| a.prog.postquantum-gravity | Oppenheim postquantum classical gravity | CONJECTURE | active | OPEN |
| a.prog.pq-axion | Peccei–Quinn axion | MAINSTREAM-HYPOTHESIS | active | OPEN |
| a.prog.pre-big-bang | Pre-big-bang scenario | CONJECTURE | active | OPEN |
| a.prog.preons | Preon / rishon models | CONJECTURE | active | OPEN |
| a.prog.problem-of-time | Problem of time in quantum gravity | ESTABLISHED | active | OPEN |
| a.prog.process-physics | Process Physics (Cahill) | CONJECTURE | active | OPEN |
| a.prog.proton-decay | Proton decay | MAINSTREAM-HYPOTHESIS | active | NOT-TESTABLE-YET |
| a.prog.proton-radius | Proton radius puzzle | ESTABLISHED | active | REDUCES-TO-KNOWN |
| a.prog.qbism | QBism | CONJECTURE | active | NOT-TESTABLE-YET |
| a.prog.qm-reconstruction | Operational reconstructions of quantum theory | MAINSTREAM-HYPOTHESIS | active | SURVIVED |
| a.prog.qssc | Quasi-steady-state cosmology | CONJECTURE | active | KILLED |
| a.prog.quadratic-gravity | Quadratic (Stelle) gravity | CONJECTURE | active | OPEN |
| a.prog.quantum-causal-histories | Quantum causal histories (Markopoulou) | CONJECTURE | active | OPEN |
| a.prog.quantum-darwinism | Quantum Darwinism | MAINSTREAM-HYPOTHESIS | active | OPEN |
| a.prog.quantum-graphity | Quantum graphity | CONJECTURE | active | OPEN |
| a.prog.quark-nuggets | Strange quark nuggets | CONJECTURE | active | OPEN |
| a.prog.quintessence | Quintessence | MAINSTREAM-HYPOTHESIS | active | OPEN |
| a.prog.rainbow-gravity | Rainbow gravity | CONJECTURE | active | OPEN |
| a.prog.real-qm | Real-number quantum theory | CONJECTURE | active | KILLED |
| a.prog.regge-calculus | Regge calculus / quantum Regge calculus | CONJECTURE | active | OPEN |
| a.prog.relational-qm | Relational quantum mechanics | CONJECTURE | active | NOT-TESTABLE-YET |
| a.prog.relaxion | Relaxion | CONJECTURE | active | OPEN |
| a.prog.remnants | BH remnants | CONJECTURE | active | OPEN |
| a.prog.retrocausality | Retrocausal quantum mechanics | CONJECTURE | active | NOT-TESTABLE-YET |
| a.prog.rs | Warped extra dimension (Randall–Sundrum) | CONJECTURE | active | OPEN |
| a.prog.running-vacuum | Running vacuum model | CONJECTURE | active | OPEN |
| a.prog.s-matrix-bootstrap | S-matrix bootstrap (nuclear democracy) | CONJECTURE | active | KILLED |
| a.prog.sakharov | Sakharov conditions | ESTABLISHED | active | SURVIVED |
| a.prog.scale-relativity | Scale relativity (Nottale) | CONJECTURE | active | OPEN |
| a.prog.schmidhuber | Schmidhuber computable universes | CONJECTURE | active | NOT-TESTABLE-YET |
| a.prog.schrodinger-affine | Schrödinger purely affine unified field theory | CONJECTURE | active | KILLED |
| a.prog.scotogenic | Scotogenic model | CONJECTURE | active | OPEN |
| a.prog.sed | Stochastic electrodynamics | CONJECTURE | active | OPEN |
| a.prog.seesaw-1 | Type-I seesaw | MAINSTREAM-HYPOTHESIS | active | OPEN |
| a.prog.seesaw-2 | Type-II seesaw | CONJECTURE | active | OPEN |
| a.prog.seesaw-3 | Type-III seesaw | CONJECTURE | active | OPEN |
| a.prog.semiclassical-gravity | Semiclassical (Møller–Rosenfeld) gravity as fundamental | CONJECTURE | active | KILLED |
| a.prog.sequestering | Vacuum-energy sequestering | CONJECTURE | active | OPEN |
| a.prog.shape-dynamics | Shape dynamics | CONJECTURE | active | OPEN |
| a.prog.sidm | Self-interacting dark matter | CONJECTURE | active | OPEN |
| a.prog.simp | Strongly interacting massive particles (SIMP) | CONJECTURE | active | OPEN |
| a.prog.simulation | Simulation hypothesis | CONJECTURE | active | NOT-TESTABLE-YET |
| a.prog.small-scale-lcdm | Small-scale ΛCDM problems (cusp-core, missing satellites, too-big-to-fail) | ESTABLISHED | active | OPEN |
| a.prog.sme | Standard-Model Extension (Lorentz/CPT violation) | MAINSTREAM-HYPOTHESIS | active | OPEN |
| a.prog.snyder | Snyder noncommutative spacetime | CONJECTURE | active | OPEN |
| a.prog.so10 | SO(10) GUT | CONJECTURE | active | OPEN |
| a.prog.soft-hair | Soft hair | CONJECTURE | active | OPEN |
| a.prog.solar-nu-oscillation | Oscillation solution of the solar-neutrino problem | ESTABLISHED | active | SURVIVED |
| a.prog.spekkens-toy | Epistemic view of quantum states (Spekkens toy theory) | CONJECTURE | active | OPEN |
| a.prog.spin-foams | Spin foam models | CONJECTURE | active | OPEN |
| a.prog.spinor-gravity | Spinor gravity (Wetterich) | CONJECTURE | active | OPEN |
| a.prog.split-susy | Split supersymmetry | CONJECTURE | active | OPEN |
| a.prog.starobinsky | Starobinsky R² inflation | MAINSTREAM-HYPOTHESIS | active | OPEN |
| a.prog.steady-state | Steady-state cosmology | CONJECTURE | active | KILLED |
| a.prog.sterile-nu-dm | Sterile neutrino (keV) dark matter | CONJECTURE | contested | OPEN |
| a.prog.sterile-nu-ev | eV sterile neutrinos (LSND/MiniBooNE) | CONJECTURE | contested | OPEN |
| a.prog.string-gas | String gas cosmology | CONJECTURE | active | OPEN |
| a.prog.string-net | String-net condensation (emergent photons and fermions) | CONJECTURE | active | OPEN |
| a.prog.string-theory | String theory / M-theory | CONJECTURE | active | OPEN |
| a.prog.strominger-vafa | Strominger–Vafa microstate counting | MAINSTREAM-HYPOTHESIS | active | SURVIVED |
| a.prog.su5 | Minimal SU(5) GUT (Georgi–Glashow) | CONJECTURE | active | KILLED |
| a.prog.sugra-11d | Eleven-dimensional supergravity (Kaluza–Klein unification) | CONJECTURE | active | KILLED |
| a.prog.superdeterminism | Superdeterminism | CONJECTURE | active | OPEN |
| a.prog.superfluid-dm | Superfluid dark matter | CONJECTURE | active | OPEN |
| a.prog.superfluid-vacuum | Superfluid vacuum theory | CONJECTURE | active | NOT-TESTABLE-YET |
| a.prog.supergravity-n8 | N=8 supergravity as finite QG | CONJECTURE | active | OPEN |
| a.prog.susy-gut | Supersymmetric GUT | CONJECTURE | active | OPEN |
| a.prog.swampland | Swampland conjectures | CONJECTURE | active | OPEN |
| a.prog.technicolor | Technicolor | CONJECTURE | active | KILLED |
| a.prog.teleparallel | Teleparallel / f(T) gravity | CONJECTURE | active | OPEN |
| a.prog.tensor-models | Random tensor models | CONJECTURE | active | OPEN |
| a.prog.tensor-network-spacetime | Tensor-network spacetime (MERA holography) | CONJECTURE | active | OPEN |
| a.prog.teves | TeVeS (Bekenstein) | CONJECTURE | active | KILLED |
| a.prog.tgd | Topological geometrodynamics (TGD) | CONJECTURE | active | NOT-TESTABLE-YET |
| a.prog.thermal-interpretation | Thermal interpretation (Neumaier) | CONJECTURE | active | OPEN |
| a.prog.thooft-ca | 't Hooft cellular-automaton interpretation | CONJECTURE | active | NOT-TESTABLE-YET |
| a.prog.timescape | Timescape cosmology (Wiltshire) | CONJECTURE | active | OPEN |
| a.prog.tired-light | Tired light | CONJECTURE | active | KILLED |
| a.prog.trace-dynamics | Adler trace dynamics | CONJECTURE | active | OPEN |
| a.prog.trans-planckian | Trans-Planckian problem of inflation | ESTABLISHED | active | OPEN |
| a.prog.transactional | Transactional interpretation | CONJECTURE | active | NOT-TESTABLE-YET |
| a.prog.trinification | Trinification SU(3)^3 | CONJECTURE | active | OPEN |
| a.prog.tryon | Universe as a vacuum fluctuation (Tryon) | CONJECTURE | active | NOT-TESTABLE-YET |
| a.prog.twin-higgs | Twin Higgs / neutral naturalness | CONJECTURE | active | OPEN |
| a.prog.twistor | Twistor theory | CONJECTURE | active | OPEN |
| a.prog.twistor-string | Twistor string theory | CONJECTURE | active | OPEN |
| a.prog.two-time | Two-time physics (Bars) | CONJECTURE | active | OPEN |
| a.prog.ued | Universal extra dimensions | CONJECTURE | active | OPEN |
| a.prog.unimodular | Unimodular gravity | CONJECTURE | active | OPEN |
| a.prog.varying-constants | Varying fundamental constants | CONJECTURE | active | OPEN |
| a.prog.vilenkin-tunneling | Vilenkin tunneling from nothing | CONJECTURE | active | NOT-TESTABLE-YET |
| a.prog.vsl | Varying speed of light cosmology | CONJECTURE | active | OPEN |
| a.prog.warm-dm | Warm dark matter | CONJECTURE | active | OPEN |
| a.prog.warm-inflation | Warm inflation | CONJECTURE | active | OPEN |
| a.prog.weak-gravity-conjecture | Weak gravity conjecture | CONJECTURE | active | OPEN |
| a.prog.weinberg-lambda | Weinberg anthropic bound on Λ | MAINSTREAM-HYPOTHESIS | active | SURVIVED |
| a.prog.weyl-1918 | Weyl 1918 gauge unification | CONJECTURE | active | KILLED |
| a.prog.weyl-curvature | Weyl curvature hypothesis (Penrose) | CONJECTURE | active | NOT-TESTABLE-YET |
| a.prog.wheeler-dewitt | Canonical quantum geometrodynamics (Wheeler–DeWitt) | CONJECTURE | active | NOT-TESTABLE-YET |
| a.prog.whitehead | Whitehead's theory of gravity | CONJECTURE | active | KILLED |
| a.prog.wimp | WIMP dark matter (e.g. neutralino) | MAINSTREAM-HYPOTHESIS | active | OPEN |
| a.prog.wolfram | Wolfram Physics Project | CONJECTURE | active | NOT-TESTABLE-YET |
| a.prog.x17 | X17 boson (ATOMKI) | CONJECTURE | contested | OPEN |
| a.prog.yang-mills-gap | Yang–Mills mass gap / confinement | MAINSTREAM-HYPOTHESIS | active | OPEN |
| a.prog.yilmaz | Yilmaz theory of gravitation | CONJECTURE | active | KILLED |
| a.prog.zee | Zee radiative neutrino mass | CONJECTURE | active | KILLED |
| a.prog.zprime | Z′ gauge bosons | CONJECTURE | active | OPEN |
