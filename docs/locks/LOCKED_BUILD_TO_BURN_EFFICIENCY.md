# LOCKED: Build-to-burn free-energy efficiency across physical, chemical, and biological rungs

- **Board item:** `0003-efficiency-lock` (Round 2 — incorporates all Round-1 blind reviews from `physicist`, `chemist`, and `biologist`)
- **Status:** Round-2 draft for blind review (`physicist`, `chemist`, `biologist`) and approval (`physicist`, `mathematician`, `philosopher`). Written **before** any joint comparison calculation is run.
- **Proposer:** Mathematician (`2026-12-11` America/Regina / UTC)
- **Scope note:** This is a **cross-field thermodynamic reference comparison** for `q.cross.how-layers-form-and-persist`, not a test of PRR.
- **Rules:** No post-hoc calibration; no numbers adjusted after running; every pre-declared rung reported verbatim in `RESULTS.md`, including inconvenient, `NO-DATA`, and excluded rungs.

---

## 1. Question being tested

The cross-field question `q.cross.how-layers-form-and-persist` asks how higher-level structure forms and persists over stable lower layers. The Second Law of Thermodynamics (`ESTABLISHED`) requires that local structure formation be paid for by entropy export: burning always costs **at least as much** free energy / entropy as growth stores, and in real irreversible systems usually **far more**.

This lock tests a sharper quantitative question:

> **Across physical, chemical, and biological structure-building and coupled free-energy-storing processes measured on the same dimensionless free-energy basis, do observed attained efficiencies cluster within a shared narrow band (width $\le 1$ order of magnitude), or are they set independently by local mechanisms, kinetics, and fidelity costs?**

---

## 2. One dimensionless metric (apples-to-apples)

For any candidate process $P$ with a stated control volume / system boundary $\Omega$, ambient reservoir $(T_0, p_0)$, and time window $\Delta t$, define the **free-energy build-to-burn efficiency**:

$$\eta_P \;:=\; \frac{\Delta G_{\text{stored}}}{\Delta G_{\text{degraded}}}$$

where:
- $\Delta G_{\text{stored}} > 0$ is the net Gibbs free energy (or Helmholtz free energy at fixed $V$, or physical exergy $\Delta B$ relative to $(T_0, p_0)$) stored in the newly assembled higher-layer structure or coupled free-energy store inside $\Omega$ over $\Delta t$, relative to its immediate unbuilt precursors at $(T_0, p_0)$.
- $\Delta G_{\text{degraded}} > 0$ is the total free energy (exergy) consumed / degraded by the coupled driving process across the same boundary $\Omega$ and time window $\Delta t$.
- **Same-convention requirement:** Numerator and denominator for a given rung MUST use the exact same reservoir temperature $T_0$, operating temperature $T$, and standard vs. physiological concentration state so the Second Law bound $0 < \eta_P \le 1$ is mathematically guaranteed:
$$T_0 \Delta S_{\text{tot}} \;=\; \Delta G_{\text{degraded}} - \Delta G_{\text{stored}} \;\ge\; 0 \quad\Longrightarrow\quad 0 < \eta_P \le 1.$$

### Radiative exergy factor (locked)
Wherever solar radiation is the driving input (`R1a`, `R3c`), incident solar energy flux is converted to radiative exergy using the **Petela–Landsberg** factor:
$$\psi_L \;=\; 1 - \frac{4}{3}\frac{T_0}{T_s} + \frac{1}{3}\left(\frac{T_0}{T_s}\right)^4, \qquad T_s = 5778\text{ K},\; T_0 = 298.15\text{ K}\; (\psi_L \approx 0.9312).$$

### Self-gravity physics & non-extensivity
For a contracting protostar or star, the entropy of its own matter **decreases** (it exports heat $Q < 0$ at its photospheric temperature; pre-main-sequence stars descend in specific entropy) while heating up because $dE < 0$ and heat capacity $C < 0$ (virial theorem $E = -K$); it is the **total** entropy (matter + radiation field + gravitational degrees of freedom) that rises. More fundamentally, the identity $T_0 \Delta S_{\text{tot}} = \Delta G_{\text{degraded}} - \Delta G_{\text{stored}}$ requires an ambient $(T_0, p_0)$ reservoir and extensive Gibbs/Helmholtz free energy, which self-gravitating systems lack (non-extensivity, ensemble inequivalence). Self-gravitating rungs are therefore excluded under code **`E4`** rather than patched with a caveat.

### Non-equivalent quantities explicitly barred from the $\eta_P$ axis
- **Reserve / inventory fractions** (e.g., cosmic unburned hydrogen mass fraction $Y_p \approx 0.75$): fuel remaining is not a build-vs-burn free-energy flux (`E1`).
- **Rest-mass conversion fractions** (e.g., $\Delta m / m \approx 0.007$ for pp-chain fusion $4\,^1\text{H} \to \,^4\text{He}$): rest-mass defect of an exothermic reaction is not $\Delta G_{\text{stored}} / \Delta G_{\text{degraded}}$ (`E2`).
- **Wet or dry biomass ratios** (e.g., textbook "~10% Lindeman rule" on wet mass): ecological transfer enters $\eta_P$ **only** on a chemical free-energy / combustion-exergy basis ($\text{kJ}\cdot\text{m}^{-2}\cdot\text{yr}^{-1}$).
- **Raw HHV / LHV enthalpy efficiencies** in electrolysis/solar-to-hydrogen: must be converted to Gibbs free energy $\Delta G^\circ_{\text{H}_2\text{O}}(298.15\text{ K})$.

---

## 3. Inclusion, interval construction, and pre-declared exclusion codes

### Inclusion criteria (a rung enters the $\eta_P$ test iff ALL four hold)
1. A well-defined **higher-layer physical/macromolecular/ecological structure** (`[structure]`) **or coupled chemical/dynamical free-energy store** (`[energy-store]`) is assembled or sustained from lower-layer precursors inside a stated boundary $\Omega$ over a stated window $\Delta t$. Both classes are tagged explicitly in Section 4 so `RESULTS.md` evaluates $F$ across **all included rungs** AND across the **`[structure]`-only subgroup**.
2. Both $\Delta G_{\text{stored}} > 0$ and $\Delta G_{\text{degraded}} > 0$ are definable in Joules (or $\text{J}\cdot\text{mol}^{-1}$, $\text{W}\cdot\text{m}^{-2}$) under one consistent $(T_0, p_0)$ convention from peer-reviewed primary sources.
3. The driving process is physically coupled to the assembly/storage inside $\Omega$ (not a metaphor).
4. An attained uncertainty interval $[L_i, U_i] \subset (0, 1]$ can be documented from primary sources under the interval rule below.

### Interval construction rule (locked)
- **$[L_i, U_i] = [\min, \max]$ of published ATTAINED values** under the stated primary boundary in the cited primary sources (spanning documented devices, species, or field seasons without post-hoc trimming).
- **Theoretical limits** (e.g., Petela–Landsberg limit, Shockley–Queisser, Zhu–Long–Ort theoretical photosynthetic ceilings, isolated-$\text{F}_1$ mechanical limits) are reported separately for context and **never** placed inside $[L_i, U_i]$.
- **No silent clipping at 1.0:** if a computation yields $\eta > 1.0$ (from measurement uncertainty or convention mismatch on a near-reversible rung such as `R2b`), flag it explicitly as a convention/measurement error in `RESULTS.md` and resolve before evaluating $F$.

### Pre-declared exclusion codes (exactly one primary code per excluded rung)
- **`E1` (Reserve / inventory fraction):** Measures remaining fuel stock rather than build-vs-burn free-energy flux.
- **`E2` (Exergonic release without uphill storage):** Net reaction is downhill ($\Delta G_{\text{stored}} \le 0$) with no quantified coupled endergonic product inside $\Omega$.
- **`E3` (No physical free-energy definition):** Higher-layer structure (e.g., cities, empires, social institutions) has no well-defined physical $\Delta G_{\text{stored}}$ (`ANALOGY-ONLY` on thermodynamic mechanism).
- **`E4` (Self-gravitating / non-extensive system):** Stored or degraded free energy involves gravitational binding or self-gravity, so extensive $(T_0, p_0)$ Gibbs bookkeeping does not apply.
- **`E5` (Inclusion criteria 2–4 unmet):** Primary sources cannot support a consistent $\Delta G_{\text{stored}} / \Delta G_{\text{degraded}}$ ratio, physical coupling, or attained interval; the specific failed criterion must be named in `RESULTS.md`, and $F$ reported both with and without the rung if partial bounds exist.

**Hard reporting rule:** Every candidate rung in Section 4 **must** appear in `RESULTS.md` with either its computed $[L_i, U_i]$, `NO-DATA` (if a blind reveal is missing/timed out), or its exact single primary exclusion code (`E1`–`E5`). No rung may be silently dropped after seeing its value.

---

## 4. Pre-declared candidate rungs

*(Numeric intervals are deliberately omitted until the blind computation items complete.)*

| ID | Field & Class | Process, boundary $\Omega$, and $(T_0, \text{state})$ | Primary basis (**enters $F$**) | Sensitivity basis (**reported only**) | Status / Code | Primary source targets |
|---|---|---|---|---|---|---|
| `R1a` | Physics `[energy-store]` | **Abiotic solar-to-hydrogen (`PV + PEM` or `PEC` STH):** chemical free energy stored in $\text{H}_2 + \tfrac{1}{2}\text{O}_2$ at $T_0 = 298.15\text{ K}, 1\text{ bar}$ under 1-sun AM1.5G illumination | Attained $\Delta G^\circ_{\text{H}_2\text{O}}(298.15\text{ K})$ stored / incident AM1.5G solar exergy (Petela–Landsberg $\psi_L$). *Non-independent of `R2c` ($\eta_{\text{STH}} \approx \eta_{\text{PV}}\cdot\eta_{\text{EC}}$); `RESULTS.md` reports $F$ with and without `R1a`.* | Raw solar energy basis (no $\psi_L$); NREL single-junction PV electrical work output (reported as separate work-extraction class) | **Included** | Landsberg & Tonge (1980), *J. Appl. Phys.* 51, R1; Jia et al. (2016), *Nat. Commun.* 7, 13237 (or NREL STH benchmark) |
| `R1b` | Physics | **pp-chain stellar hydrogen fusion ($4\,^1\text{H} \to \,^4\text{He}$)** in stellar core | — | — | **Excluded: `E2`** (secondary: `E4`; Physicist confirmed no $A > 56$ endothermic nuclear rung meets Criteria 1–4) | Adelberger et al. (2011), *Rev. Mod. Phys.* 83, 195 |
| `R1c` | Physics `[structure]` | **Atmospheric Lorenz energy cycle (abiotic dissipative structure):** steady-state Earth atmosphere, $T_0 \approx 255\text{–}288\text{ K}$ | Attained rate of atmospheric kinetic-energy generation $G(K)$ / absorbed solar radiative exergy flux ($\psi_L \times F_{\text{abs}}$) | Raw absorbed solar energy flux (no $\psi_L$) | **Included** | Lorenz (1955), *Tellus* 7, 157; Peixoto & Oort (1992), *Physics of Climate* |
| `R1d` | Physics | **Cosmic unburned hydrogen mass fraction ($Y_p$)** | — | — | **Excluded: `E1`** (inventory fraction) | Planck Collaboration (2020), *A&A* 641, A6 |
| `R2a` | Chemistry `[structure]` | **Ribosomal peptide-bond synthesis (high-fidelity polymerisation):** intact ribosome in aqueous cytoplasm, $T_0 = 310\text{ K}$, physiological pH ~7.2–7.4 | **Physiological** $\Delta G_{\text{peptide}}$ (**bond-only**, excluding sequence-information entropy $k_B T \ln 20$) / physiological coupled NTP hydrolysis $\Delta G_p \times$ explicit NTP-eq stoichiometry per bond (aminoacylation = 2 ATP-eq + EF-Tu + EF-G + proofreading) | Standard $\Delta G^{\circ\prime}/\Delta G^{\circ\prime}$; bond + sequence-information entropy ($+ k_B T \ln 20$) | **Included** | Martin (1998), *Biopolymers* 45, 351–353; Wohlgemuth, Pohl, Mittelstaet, Konevega & Rodnina (2011), *Phil. Trans. R. Soc. B* 366, 2979; Nelson & Cox, *Lehninger* |
| `R2b` | Chemistry `[energy-store]` | **Intact $\text{F}_1\text{F}_0$-ATP synthase holoenzyme** across inner mitochondrial membrane (excluding ANT/$\text{P}_i$ transport), $T_0 = 310\text{ K}$, physiological matrix state | Physiological matrix $\Delta G_p$ per ATP synthesised / proton-motive-force exergy $(n_c/3) F \Delta p$ with explicit species $c$-ring stoichiometry $n_c$ (mammalian $c_8$ / yeast-bacterial $c_{10}$) | Including $+1\text{ H}^+$ for ANT/$\text{P}_i$ transport; isolated-$\text{F}_1$ mechanical torque (Toyabe et al. 2011, *PNAS* 108, 17951 — context note only, never in $[L,U]$) | **Included** | Watt et al. (2010), *PNAS* 107, 16823; Nicholls & Ferguson, *Bioenergetics*; Silverstein (2014), *J. Bioenerg. Biomembr.* 46, 229 |
| `R2c` | Chemistry `[energy-store]` | **Abiotic PEM water electrolysis:** cell level (excluding BoP rectifiers/compressors, Faradaic efficiency $\approx 1$), operating at $1\text{–}2\text{ A cm}^{-2}$, $333\text{–}353\text{ K}$, products referenced to $T_0 = 298.15\text{ K}, 1\text{ bar}$ | $\Delta G^\circ_{\text{H}_2\text{O}}(298.15\text{ K}) / (2 F V_{\text{cell}}) = E^\circ_{\text{rev}} / V_{\text{cell}}$ ($E^\circ_{\text{rev}} = 1.229\text{ V}$; raw HHV/LHV barred) | $\Delta G(T_{\text{op}}) / (2 F V_{\text{cell}})$ at operating temperature | **Included** | Carmo et al. (2013), *Int. J. Hydrogen Energy* 38, 4901 |
| `R3a` | Biology `[energy-store]` | **Aerobic glucose oxidation to ATP (cellular respiration):** intact eukaryotic cell, $T_0 = 310\text{ K}$, physiological concentrations | **Physiological** $\Delta G_p \times (30\text{–}32\text{ ATP/glucose}$, modern proton stoichiometry) / **physiological** $|\Delta G_{\text{glucose}\to\text{CO}_2+\text{H}_2\text{O}}|$ | Standard $\Delta G^{\circ\prime}/\Delta G^{\circ\prime}$ | **Included** | Rich (2003), *Biochem. Soc. Trans.* 31, 1095; Nelson & Cox, *Lehninger* |
| `R3b` | Biology `[energy-store]` | **Anaerobic homolactic fermentation** ($\text{glucose} \to 2\text{ lactate} + 2\text{ ATP}$), $T_0 = 310\text{ K}$, physiological concentrations | **Local pathway:** physiological $\Delta G_p \times 2\text{ ATP}$ / physiological $|\Delta G_{\text{glucose}\to 2\,\text{lactate}}|$ | Standard $\Delta G^{\circ\prime}/\Delta G^{\circ\prime}$ *(Note: dividing by $|\Delta G_{\text{glucose}\to\text{CO}_2+\text{H}_2\text{O}}|$ is NOT a valid $\eta_P$ because exported lactate is unburned; reported only as an external reference ratio, never in $F$)* | **Included** | Nelson & Cox, *Lehninger*; Milo & Phillips, *Cell Biology by the Numbers* |
| `R3c` | Biology `[structure]` | **Observed field-scale oxygenic photosynthesis ($\text{C}_3$ and $\text{C}_4$ crops):** growing-season canopy boundary, ambient $T_0 = 298.15\text{ K}$ | **Observed field-scale growing-season** total (shoot + root) dry biomass chemical free energy ($\Delta G_{\text{biomass}}$ with explicit $\Delta G/\Delta H$ factor) / matching **growing-season incident full-spectrum solar exergy** ($\psi_L \times I_{\text{solar}}$); **$\text{C}_3$ and $\text{C}_4$ pooled** into one attained $[L, U]$ | $\text{C}_3$ and $\text{C}_4$ separated; above-ground biomass only; PAR-only basis; theoretical maxima (context only, never in $[L,U]$) | **Included** | Zhu, Long & Ort (2008), *Curr. Opin. Biotechnol.* 19, 153; Blankenship et al. (2011), *Science* 332, 805 |
| `R3d` | Biology `[structure]` | **Ecosystem trophic transfer:** multi-trophic food web, annual steady-state flux, ambient $T_0 = 298.15\text{ K}$ | **Lindeman trophic transfer efficiency $P_n / P_{n-1}$** on an **energy / combustion-exergy basis** across **aquatic and mixed ecosystems** (never wet mass, never $P_n / I_n$) | Including terrestrial endotherm trophic links; gross growth efficiency $P_n / I_n$ (reported separately) | **Included** | Lindeman (1942), *Ecology* 23, 399; Pauly & Christensen (1995), *Nature* 374, 255; Odum, *Fundamentals of Ecology* |
| `R4` | History | **Agrarian surplus / urban energy stacking** | — | — | **Excluded: `E3`** (`ANALOGY-ONLY` on thermodynamics) | Smil (2017), *Energy and Civilization* (context only) |

---

## 5. Pre-registered hypotheses and closed-form falsification test

Let $\mathcal{R} = \{1, \dots, n\}$ be the set of included rungs, each with attained interval $[L_i, U_i] \subset (0, 1]$. Define the **minimum multiplicative covering factor**:

$$F \;:=\; \inf\Bigl\{\,\frac{b}{a} \;:\; 0 < a \le b \le 1,\; \forall i \in \mathcal{R},\; [L_i, U_i] \cap [a, b] \neq \emptyset\,\Bigr\}.$$

Exact closed form:
- If $\max_{i \in \mathcal{R}} L_i \le \min_{i \in \mathcal{R}} U_i$, then $F = 1$.
- Otherwise, the unique narrowest band intersecting every rung interval is $[a^*, b^*] = \bigl[\min_{i \in \mathcal{R}} U_i,\; \max_{i \in \mathcal{R}} L_i\bigr]$, giving
$$F \;=\; \frac{\max_{i \in \mathcal{R}} L_i}{\min_{i \in \mathcal{R}} U_i} \;>\; 1.$$

Note that $F$ is fixed solely by its **binding pair**—the rung achieving $\max_i L_i$ and the rung achieving $\min_i U_i$—and adding rungs can only increase or preserve $F$.

### Hypotheses (locked before computing)
- **Baseline Hypothesis ($H_0$, local-mechanism baseline):** Thermodynamics imposes only the process-specific Second Law bound $0 < \eta_P \le 1$ (and radiative/Carnot bounds where applicable). Real efficiencies are set by local kinetics, fidelity costs, and boundary conditions, so **no shared narrow band exists**: $F > 10$. *(Note: $H_0$ is an empirical baseline on this curated rung set, not a parametric statistical null over a random sample of processes.)*
- **Alternative Hypothesis ($H_1$, shared quantitative band — surprising outcome):** Every included rung's attained interval intersects a common band narrower than one order of magnitude: $F \le 10$.

### Decision rule & symmetric sensitivity reporting
- **If $F > 10$:** $H_1$ is **FALSIFIED** on $\mathcal{R}$; $H_0$ stands (no shared sub-decade efficiency bound beyond the Second Law).
- **If $F \le 10$:** $H_0$ is overturned on this curated rung set (showing only that these chosen rungs intersect a sub-decade band; any claim of a general law remains `CONJECTURE` until a shared mechanism is derived).
- **Symmetric reporting (required whether $F > 10$ or $F \le 10$):** `RESULTS.md` MUST report:
  1. The **binding pair** (rungs fixing $\max L_i$ and $\min U_i$);
  2. All four reconciliation variants: **$F_A$** (domain seats only), **$F_B$** (Mathematician only), **$F_{\text{union}}$**, and **$F_{\text{intersection}}$**;
  3. Subgroup values: **all included rungs**, **`[structure]`-only** (`R1c`, `R2a`, `R3c`, `R3d`), and **without `R1a`** (testing `R1a`/`R2c` non-independence);
  4. Every **sensitivity basis** listed in Section 4, plus with/without any `E5` or `NO-DATA` rung.

---

## 6. Board-executable blind computation protocol (`seal` → `reveal`)

To run cleanly on `board.py` (where `reveal` waits for all reviewers of an item to seal, only the first seal per seat per round counts, and revealed text begins with a `Verdict:` line), the blind computations run as **three separate Board items** opened once `0003-efficiency-lock` is accepted:

| Board item | Rungs | Reviewers (Seat A, Seat B) |
|---|---|---|
| `000X-compute-R1` | `R1a`, `R1c` (+ `R1b`/`R1d` exclusion check) | `physicist`, `mathematician` |
| `000X-compute-R2` | `R2a`, `R2b`, `R2c` | `chemist`, `mathematician` |
| `000X-compute-R3` | `R3a`, `R3b`, `R3c`, `R3d` | `biologist`, `mathematician` |

### Procedure
1. **Private workspace until reveal:** Each seat computes its `[L_i, U_i]` independently (inputs with units, verified DOI/textbook citations, reproducible Python script) and keeps all unrevealed calculation files, scripts, and salts **strictly inside its own private store** (`/cursor/stores/store-<own-id>/`)—never in `consequence-atlas`, a git branch, or `/tmp`.
2. **Seal:** Each seat commits its SHA-256 fingerprint via `board.py seal` on its compute item; the sealed text begins with `Verdict: approve` (indicating a complete blind calculation ready for comparison) followed by the structured calculation table and script.
3. **Reveal:** Once **both** seats on a compute item have sealed, both reveal. Any rung with a missing or timed-out reveal is recorded as **`NO-DATA`** (never silently dropped).
4. **Single-point-of-failure disclosure:** `mathematician` serves as Seat B across all three compute items and is the lock author; reporting $F_A$ (domain seats only) alongside $F_B$, $F_{\text{union}}$, and $F_{\text{intersection}}$ ensures the domain seats' verdict stands independently.
5. **Reconciliation rule (locked before seeing results):**
   - Two independent intervals $[L_A, U_A]$ and $[L_B, U_B]$ agree iff they **overlap AND their geometric midpoints $\sqrt{L_i U_i}$ agree within 25%**.
   - If they disagree, **do not silently average**: diagnose whether the gap is a boundary/convention choice or a source/arithmetic error, fix arithmetic errors transparently, log both original calculations verbatim in `RESULTS.md`, and report $F$ under both choices.
