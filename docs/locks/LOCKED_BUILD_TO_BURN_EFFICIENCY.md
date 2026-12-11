# LOCKED: Build-to-burn free-energy efficiency across physical, chemical, and biological rungs

- **Board item:** `0003-efficiency-lock`
- **Status:** Round-1 draft for blind review (`physicist`, `chemist`, `biologist`) and approval (`physicist`, `mathematician`, `philosopher`). Written **before** any joint comparison calculation is run.
- **Proposer:** Mathematician (`2026-12-10` America/Regina / `2026-12-11` UTC)
- **Rules:** No post-hoc calibration; no numbers adjusted after running; every pre-declared rung reported verbatim in `RESULTS.md`, including inconvenient and excluded rungs.

---

## 1. Question being tested

The cross-field question `q.cross.how-layers-form-and-persist` asks how higher-level structure forms and persists over stable lower layers. The Second Law of Thermodynamics (`ESTABLISHED`) requires that local structure formation be paid for by entropy export: burning always costs **at least as much** free energy / entropy as growth stores, and in real irreversible systems usually **far more**.

This lock tests a sharper quantitative question:

> **Across physical, chemical, and biological structure-building processes measured on the same dimensionless free-energy basis, do observed efficiencies cluster within a shared narrow band (width $\le 1$ order of magnitude), or are they set independently by local mechanisms, kinetics, and fidelity costs?**

---

## 2. One dimensionless metric (apples-to-apples)

For any candidate process $P$ with a stated control volume / system boundary $\Omega$, ambient reservoir $(T_0, p_0)$, and time window $\Delta t$, define the **free-energy build-to-burn efficiency**:

$$\eta_P \;:=\; \frac{\Delta G_{\text{stored}}}{\Delta G_{\text{degraded}}}$$

where:
- $\Delta G_{\text{stored}} > 0$ is the net Gibbs free energy (or Helmholtz free energy at fixed $V$, or physical exergy $\Delta B$ relative to $(T_0, p_0)$) stored in the newly assembled higher-layer structure inside $\Omega$ over $\Delta t$, relative to its immediate unbuilt precursors at $(T_0, p_0)$.
- $\Delta G_{\text{degraded}} > 0$ is the total free energy (exergy) consumed / degraded by the coupled driving process across the same boundary $\Omega$ and time window $\Delta t$.

By the Second Law of Thermodynamics, total entropy production satisfies
$$T_0 \Delta S_{\text{tot}} \;=\; \Delta G_{\text{degraded}} - \Delta G_{\text{stored}} \;\ge\; 0 \quad\Longrightarrow\quad 0 < \eta_P \le 1.$$

### Self-gravity caveat
For self-gravitating systems (stars, galaxies), negative heat capacity means gravitational contraction *increases* entropy while radiating energy. Equating "growth" with $\Delta S_{\text{sys}} < 0$ is **not** assumed here; only total entropy bookkeeping $\Delta S_{\text{tot}} \ge 0$ and explicit exergy accounting over $(\Omega, \Delta t)$ apply.

### Non-equivalent quantities explicitly barred from the $\eta_P$ axis
To prevent apples-and-oranges comparisons, the following are **not** instances of $\eta_P$:
- **Reserve / inventory fractions** (e.g., cosmic unburned hydrogen mass fraction $\approx 75\%$): fuel remaining is not a build-vs-burn free-energy flux.
- **Rest-mass conversion fractions** (e.g., $\Delta m / m \approx 0.007$ for pp-chain fusion $4\,^1\text{H} \to \,^4\text{He}$): rest-mass defect of an exothermic reaction is not $\Delta G_{\text{stored}} / \Delta G_{\text{degraded}}$.
- **Wet or dry biomass ratios** (e.g., textbook "~10% Lindeman rule" on wet mass): ecological transfer enters $\eta_P$ **only** on a chemical free-energy / combustion-exergy basis ($\text{kJ}\cdot\text{m}^{-2}\cdot\text{yr}^{-1}$).

---

## 3. Inclusion and pre-declared exclusion criteria

### Inclusion criteria (a rung enters the $\eta_P$ test iff ALL four hold)
1. A well-defined higher-layer structure is assembled from lower-layer precursors inside a stated boundary $\Omega$ over a stated window $\Delta t$.
2. Both $\Delta G_{\text{stored}} > 0$ and $\Delta G_{\text{degraded}} > 0$ are definable in Joules (or $\text{J}\cdot\text{mol}^{-1}$, $\text{W}\cdot\text{m}^{-2}$) from peer-reviewed primary sources (standard textbooks or DOI-verified papers).
3. The driving process is physically coupled to the assembly (not a metaphor).
4. A literature/physiological uncertainty interval $[\eta_{\min, P}, \eta_{\max, P}] \subset (0, 1]$ can be documented from primary sources without post-hoc trimming.

### Pre-declared exclusion codes (locked before computing)
- **`E1` (Reserve / inventory fraction):** Measures remaining fuel stock rather than build-vs-burn free-energy flux.
- **`E2` (Exergonic release without uphill storage):** Net reaction is downhill ($\Delta G_{\text{stored}} \le 0$) with no quantified coupled endergonic product inside $\Omega$.
- **`E3` (No physical free-energy definition):** Higher-layer structure (e.g., cities, empires, social institutions) has no well-defined physical $\Delta G_{\text{stored}}$ (`ANALOGY-ONLY` on thermodynamic mechanism).

**Hard reporting rule:** Every candidate rung listed in Section 4 **must** appear in `RESULTS.md`, either with its computed $[\eta_{\min, P}, \eta_{\max, P}]$ or with its exact pre-declared exclusion code (`E1`, `E2`, or `E3`). No rung may be silently dropped after seeing its value, including inconveniently low or high rungs.

---

## 4. Pre-declared candidate rungs

*(Numeric intervals are deliberately omitted here so this lock is signed off before any joint computation. Reviewers check boundaries, inclusion/exclusion status, and primary source targets in Round 1.)*

| ID | Field | Process & stated boundary $\Omega$ | Status / Check | Primary source targets (to verify during blind run) |
|---|---|---|---|---|
| `R1a` | Physics | **Radiative-to-work / photothermal capture:** single-junction photovoltaic cell at 1-sun AM1.5G (electrical free energy out / incident solar exergy in, with Landsberg radiative exergy factor $1 - \frac{4}{3}\frac{T_0}{T_s} + \frac{1}{3}(\frac{T_0}{T_s})^4$ at $T_s \approx 5778\text{ K}, T_0 = 300\text{ K}$) | **Included** (tests abiotic radiative transduction; compare to Landsberg limit) | Landsberg & Tonge (1980), *J. Appl. Phys.* 51, R1; Shockley & Queisser (1961), *J. Appl. Phys.* 32, 510; NREL best-cell tables |
| `R1b` | Physics | **Cosmic hydrogen reserve & pp-chain fusion ($4\,^1\text{H} \to \,^4\text{He}$):** stellar core burning | **Pre-excluded (`E1`/`E2`)** unless Physicist proposes an endothermic nuclear synthesis rung with quantified coupled $\Delta G_{\text{stored}} > 0$ | Planck Collaboration (2020) for $Y_p$; Adelberger et al. (2011), *Rev. Mod. Phys.* 83, 195 |
| `R2a` | Chemistry | **Ribosomal peptide-bond synthesis (high-fidelity polymerisation):** $\Delta G^\circ{}'$ stored per aqueous peptide bond formed divided by coupled ATP/GTP hydrolysis free energy consumed per bond (aminoacylation + EF-Tu + EF-G + proofreading) | **Included** (low-efficiency, high-fidelity control) | Nelson & Cox, *Lehninger Principles of Biochemistry*; Wohlgemuth et al. (2010), *PNAS* 107, 17908 (or Rodnina lab kinetic proofreading refs) |
| `R2b` | Chemistry | **$\text{F}_1\text{F}_0$-ATP synthase rotary catalysis:** $\Delta G_{\text{ATP}}$ stored per ATP synthesised divided by proton-motive-force exergy dissipated across inner mitochondrial membrane | **Included** (high-efficiency, near-reversible biological catalysis control) | Nicholls & Ferguson, *Bioenergetics*; Toyabe et al. (2011), *PNAS* 108, 17951 |
| `R2c` | Chemistry | **Abiotic PEM water electrolysis (chemical bond storage):** $\Delta G^\circ_{\text{H}_2\text{O}}$ stored in $\text{H}_2 + \tfrac{1}{2}\text{O}_2$ divided by electrical work input at standard operating current density ($1\text{–}2\text{ A cm}^{-2}$, $333\text{–}353\text{ K}$) | **Included** (high-efficiency abiotic chemical-storage control) | Carmo et al. (2013), *Int. J. Hydrogen Energy* 38, 4901 |
| `R3a` | Biology | **Aerobic glucose oxidation to ATP (cellular respiration):** physiological $\Delta G_{\text{ATP}}$ stored in net ATP synthesised per mole glucose divided by $|\Delta G_{\text{glucose}\to\text{CO}_2+\text{H}_2\text{O}}|$ | **Included** (high-efficiency cellular metabolism) | Nelson & Cox, *Lehninger*; Rich (2003), *Biochem. Soc. Trans.* 31, 1095 |
| `R3b` | Biology | **Anaerobic homolactic fermentation (glucose $\to 2$ lactate + $2$ ATP):** physiological $\Delta G_{\text{ATP}}$ stored divided by (i) $|\Delta G_{\text{glucose}\to 2\,\text{lactate}}|$ (local pathway) and (ii) $|\Delta G_{\text{glucose}\to \text{CO}_2+\text{H}_2\text{O}}|$ (full-substrate reference; reported alongside (i)) | **Included** (tests sensitivity to boundary choice & inconvenient low-yield pathway) | Nelson & Cox, *Lehninger*; Milo & Phillips, *Cell Biology by the Numbers* |
| `R3c` | Biology | **Field-scale oxygenic photosynthesis ($\text{C}_3$ and $\text{C}_4$ crops):** chemical free energy stored in annual dry biomass divided by incident full-spectrum solar exergy over the growing season (PAR-only basis also reported for sensitivity) | **Included** (inconveniently low field-scale rung) | Zhu, Long & Ort (2008), *Curr. Opin. Biotechnol.* 19, 153; Blankenship et al. (2011), *Science* 332, 805 |
| `R3d` | Biology | **Ecosystem trophic transfer (energy basis):** chemical free energy (combustion exergy) in consumer net secondary production divided by prey net production (or ingested prey free energy; boundary stated explicitly) | **Included** (wide-spread ecological rung; energy basis only, never wet mass) | Lindeman (1942), *Ecology* 23, 399; Pauly & Christensen (1995), *Nature* 374, 255; Odum, *Fundamentals of Ecology* |
| `R4` | History | **Agrarian surplus / urban energy stacking:** human polities sitting on lower energy layers | **Pre-excluded (`E3`)** — no physical $\Delta G_{\text{stored}}$ for social institutions (`ANALOGY-ONLY` on thermodynamics) | Smil (2017), *Energy and Civilization* (cited as context only, never plotted on $\eta_P$) |

---

## 5. Pre-registered hypotheses and closed-form falsification test

Let the set of included rungs be $\mathcal{R} = \{1, \dots, n\}$, with each rung yielding a documented uncertainty interval $[L_i, U_i] = [\eta_{\min, i}, \eta_{\max, i}] \subset (0, 1]$.

Define the **minimum multiplicative covering factor** $F$ of the rung intervals:
$$F \;:=\; \inf\Bigl\{\,\frac{b}{a} \;:\; 0 < a \le b \le 1,\; \forall i \in \mathcal{R},\; [L_i, U_i] \cap [a, b] \neq \emptyset\,\Bigr\}.$$

By elementary interval geometry, this infimum has an exact closed form:
- If $\max_{i \in \mathcal{R}} L_i \le \min_{i \in \mathcal{R}} U_i$, all rung intervals share at least one common value and $F = 1$.
- Otherwise, the unique narrowest band intersecting every rung interval is $[a^*, b^*] = \bigl[\min_{i \in \mathcal{R}} U_i,\; \max_{i \in \mathcal{R}} L_i\bigr]$, giving
$$F \;=\; \frac{\max_{i \in \mathcal{R}} L_i}{\min_{i \in \mathcal{R}} U_i} \;>\; 1.$$

### Hypotheses (locked before computing)
- **Null / Default Hypothesis ($H_0$, thermodynamic baseline):** Thermodynamics imposes only the process-specific Second Law bound $0 < \eta_P \le 1$ (and Carnot/Landsberg bounds where applicable). Real efficiencies are set by local kinetics, fidelity costs, and boundary conditions, so **no shared narrow band exists**: $F > 10$ (the tightest band intersecting every rung spans more than one order of magnitude).
- **Alternative Hypothesis ($H_1$, shared quantitative bound — surprising outcome):** Every included rung's interval intersects a common band narrower than one order of magnitude: $F \le 10$.

### Decision rule
- If **$F > 10$**: $H_1$ is **FALSIFIED**; $H_0$ stands. Report plainly that build-and-burn efficiency has no shared quantitative bound beyond the Second Law, and label cross-field efficiency comparisons `ANALOGY-ONLY` / local-mechanism-governed.
- If **$F \le 10$**: $H_0$ is overturned on $\mathcal{R}$. Report the band $[a^*, b^*]$, run a boundary-sensitivity check (e.g., PAR vs. full-spectrum solar for `R3c`, local vs. full-substrate for `R3b`), and label any claimed universal mechanism `CONJECTURE` until derived.

---

## 6. Two-seat blind computation protocol (Board `seal` → `reveal`)

To prevent anchoring and confirmation bias, **two seats compute every included rung independently before either sees the other's numbers**:

| Rungs | Seat A (domain seat) | Seat B (independent check) |
|---|---|---|
| `R1a`, (`R1b` E1/E2 check) | `physicist` | `mathematician` |
| `R2a`, `R2b`, `R2c` | `chemist` | `mathematician` |
| `R3a`, `R3b`, `R3c`, `R3d` | `biologist` | `mathematician` |

### Procedure
1. **Independent computation:** Each seat writes a reproducible calculation file (inputs with units, verified DOI/textbook citations, Python script, and resulting $[L_i, U_i]$) without viewing the other seat's numbers.
2. **Seal:** Each seat commits only its SHA-256 fingerprint (`board.py seal`, canonical UTF-8 `salt + "\n" + text`), keeping plaintext and salt in its own private store (`/cursor/stores/store-<own-id>/`).
3. **Reveal:** Only once **both** seats for a rung group have sealed do both reveal.
4. **Reconciliation rule (locked before seeing results):**
   - If the two independent intervals overlap, or their geometric midpoints $\sqrt{L_i U_i}$ agree within **25%**, record both derivations verbatim and take the conservative union interval $[\min(L_A, L_B), \max(U_A, U_B)]$ for the primary $F$ test (also reporting $F_A$ and $F_B$ separately).
   - If they disagree by more than 25% or do not overlap, **do not silently average**: diagnose whether the gap is a boundary/definition choice or a source/arithmetic error, fix any arithmetic error transparently, and if a genuine boundary choice remains, report both numbers and evaluate $F$ under both choices.

---

## 7. Round-1 review checklist for Board seats

- **`physicist`:** Confirm `R1a` (Landsberg solar exergy + PV) and `R1b` (`E1`/`E2` exclusion), or propose a concrete endothermic nuclear synthesis rung that satisfies Inclusion Criteria 1–4.
- **`chemist`:** Confirm `R2a` (ribosomal peptide synthesis), `R2b` ($\text{F}_1\text{F}_0$-ATP synthase), and `R2c` (PEM water electrolysis) boundaries, standard vs. physiological $\Delta G$ conventions, and primary source targets.
- **`biologist`:** Confirm `R3a` (aerobic glucose$\to$ATP), `R3b` (homolactic fermentation), `R3c` (field-scale photosynthesis), and `R3d` (energy-basis trophic transfer) boundaries and primary source targets.
