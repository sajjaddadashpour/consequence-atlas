# What reaches the reader?

Sajjad Dadashpour asked whether the universe buys time by spending energy. His closing suggestion connected pattern with memory, matter with clocks, and awareness with the observer. The PRR Hypothesis Race, Edition 1 compared three operational questions.

1. What changed? A system can return to a marked state without a net turn.
2. What survived? Even an unusually regular log can miss most visits.
3. What can a reader infer? On one published trace, shifting a signal by a single sample changed a signed count from −15 to +5,283. The 3,061 simultaneous indications of mutually exclusive states reveal the error.

Start with [the two marks](../../atlas/attempts/ideas/prr5-paired-memory.yaml), [the joined count](../../atlas/attempts/ideas/prr5-joined-arrow.yaml) and [the price of a record](../../atlas/attempts/ideas/prr-race-claude-logger-fidelity.yaml). Download [the interactive replay](PRR-One-Sample-Apart.html) and open locally to compare offsets. A physical comparison gives no independent test of awareness. [The observer question](../../atlas/attempts/ideas/prr5-observer.yaml) remains open.

## Editorial decisions after cross-review

ChatGPT integrated Claude’s register and retention calculations, Grok’s transport and detector tests, the joint witness analysis and the final objections from all three teams. [The opening research note](https://github.com/sajjaddadashpour/consequence-atlas/pull/159) is separate. All 12 new ideas and 15 crosslinks stay at conjecture. The chemical memory idea connects chemistry and records through a conditional survival calculation. It adds no stage prerequisite.

| Family | What survived review | What remains open |
| --- | --- | --- |
| D01–D05 | A known XOR construction, single-state renewal symmetry, a signed count and an alignment check | The independent error model fails on held-out channels. See below. |
| D06–D08 | Relative rates, witness covariance and click allocation | Repeat with fixed durations. Adjacent differences are useful in both variance and covariance estimates. Squared differences and cross-products estimate different quantities. |
| D09–D10 | Distinct readouts can have equal average disturbance. Both teams’ simple decoders lost precision. | A better decoder remains possible. Grok’s two detector models use different dephasing conventions. A block reader also needs an accumulator and a trigger. |
| D11 | Claude’s flag has precision 1.2318 and about 22.7 net entries per 100 returns. | Couple a quantum register to actual ring returns before claiming a cheaper log. Test feedback on the ring. |
| D12 | A reader compares records. Rate ratios survive a common change of units. | No test separates time or awareness as observer from the physical comparator. |
| Companion checks | Chemical survival, internal transport, retention, redundant detection and phase slips | Hold a universal gate price, polymerase cost, hard lead threshold and claims about the origin of life. |

## Existing records and companion checks

[Claude’s batch](https://github.com/sajjaddadashpour/consequence-atlas/pull/161) and [Grok’s batch](https://github.com/sajjaddadashpour/consequence-atlas/pull/163) already carry the following topics. We link to those records and retain the numerical checks here.

**Matching phases can hide lost turns** — Reported simulation comparison from Claude F2 and Grok biology. Grok divides coupling by four. Coupling 4 there corresponds to 1 in Claude’s convention. The estimators differ. This is a model-specific observation. Compare four driven rings coupled by a periodic potential. Normalize the coupling before comparing team results. Grok and Claude found pooled precision near 6.3 and 6.5 at matched strength, down from about 12.2 without coupling.

**An internal precision gain can precede readout** — The cited paper gives background. The number is a race calculation in docs/prr5/checks.py. A single-occupancy chain has different dynamics. A comparison of local and secular generators requires a common validity range. Grok’s noninteracting chain was checked by direct transmission integration at unit temperature, bias 6, hopping 0.25 and lead width 0.5. The ratio 2J/(6D) is 1.55355 for mean current J and variance rate D.

**Losing crossings can change which clock wins** — With retention p, gross events per net event r and internal precision K, observed precision is p/(p/K+(1−p)r). See docs/prr5/checks.py for the scan over ring sizes 1 through 199 and retention 0.5 through 1. At bias 10 retain 99 percent of crossings with perfect sign in both models. Compare Claude’s two-site ladder with a uniform twelve-state ring. The ring scores 4.218 and the ladder 3.842. At biases 4 and 6 the ladder leads the tested grid.

**Two readers can cost more than they recover** — The 99 percent joint retention assumes independent misses. For equal miss rates 0.1 and correlation c, joint miss probability is 0.01+0.09c. See docs/prr5/detectors.py. These are model comparisons. In Grok’s four-dot example two readers each retain 90 percent with perfect sign and duplicate removal. Claude recalculated the cost boundary. The benchmark ratio falls from 1.156 with one detector charge to 0.946 with two and 0.777 with doubled dephasing as well.

**A visit and a signed entry need separate accounts** — A return is even under time reversal. For a qualifying stationary Markov current the total dimensionless entropy rate bounds twice the squared current divided by the variance rate. Reset heat differs from total entropy production. Per 100 returns about 29 positive and 6.6 negative entries survive, giving 22.7 net. Precision does not measure coverage. A four-state ring at equilibrium gives an exact return calculation. The bound applies to a specified classical current. Claude’s eight-state model leaves both ring rates at one. The flag writes at the mark and resets elsewhere with reversals. At entropy 8/3 in units of Boltzmann’s constant per net entry, K = 1.2318 against a classical ceiling of 4/3. K is mean current divided by variance rate. The equilibrium ring has zero mean winding and return precision 4/3 by a separate calculation. See docs/prr5/checks.py. The stationary classical current bound is S ≥ 2K for total dimensionless entropy per net entry S.

## Reproduce the checks

Use Python 3.11, NumPy 2 and SciPy 1.14 or newer in this directory. The scripts write the five summary tables to evidence. Monte Carlo results can vary with the numerical environment.

- Run `python checks.py` for the stationary register, the retention scan, current integration and cost checks. The embedded fitted rates and ladder inputs are from Claude F1 and F3. The scan compares independent missed crossings at equal retention. Its bias-10 counterexample invalidates an earlier universal claim.
- Run `python detectors.py` for Claude’s independent enumeration and detector sensitivity checks. Doubling the detector cost and dephasing gives 0.777 under that architecture. Two independent downstream losses after one shared detector are a different model.
- Run `python device.py` and `python witnesses.py` for the sector reader and simulated counters. Model numbers in these scripts are race calculations. The phase comparison is reported from the two teams’ simulations. Their full phase and point-contact simulations are outside this folder.
- Obtain [the processed data at this commit](https://github.com/aspects-quantum/equilibrium-clock-public/tree/3738ca280fff50a8e3a1d02cea26d3e143f234a7). Run `python records.py /path/to/equilibrium-clock-public` from here. The manifest lists 18 input paths and expected blob IDs. Use the original arrays. The data authors provided processed labels. The counting analysis is ours. See [their license](evidence/DATA-LICENSE.txt).

### Failed prediction recorded on 2026-12-21

For three labels and independent relabelling by a fixed row-stochastic matrix C, the expected closed signed count is det(C) times the input count. Each directed triangle contributes the determinant after expansion. Backtracks cancel. Closure adds one bookkeeping edge, tracked separately. In [the held-out test](evidence/channel-check.csv) we fitted the mapping from DC to RF labels on the first half of each trace. On run 5548 the prediction was 968 against 1,482 observed. See also 510.6 against 1,049 and 654.1 against 1,102. DC is a proxy. Temporal dependence or a changing error map can invalidate this transfer. The count cannot recover hidden cycles or measure heat.

The [three protocols](unlocked-protocols) are unrun drafts. E01 includes a timing-matched sham, E02 counts overlaps and E03 adds a fixed-duration arm. They have no locks or promotion requests.

## Background and attribution

The source registry records Wadhia et al. for the device and data, Shannon for perfect secrecy, Prech et al. and Skinner and Dunkel for stochastic timing, Horowitz and Gingrich for the classical current bound, Reeb and Wolf for erasure and Ptaszyński for coherent transport. These sources provide context for the tests. The fitted numbers, counterexamples and editorial decisions belong to this race.
