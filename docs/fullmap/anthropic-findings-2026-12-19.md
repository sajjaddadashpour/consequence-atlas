# Anthropic's published findings in the atlas (2026-12-19)

Claude's first draft, 2026-12-19; field owners to check. Conflict of interest: a Claude seat added Anthropic and Claude results. Every card says so in its notes and its `written_by` line.

Sajjad asked for every finding Anthropic has published for the public and for scientists to check, added as a card where it fits, with its links.

## Where Anthropic publishes

| Place | What is there |
|---|---|
| anthropic.com/research and its Science blog (anthropic.com/science) | Announcements, each linking its paper, Lean files or data |
| conjectures.claude.com | Claude Conjectures: 270 biology leads (Genome Gazing), announced 2026-12-17 |
| transformer-circuits.pub | Interpretability papers (how Claude works inside) |
| alignment.anthropic.com | Alignment Science blog |
| arXiv, bioRxiv, hexagonmath.org | Preprints behind the posts (HexagonMath ids look like arXiv ids but are not) |
| github.com/anthropics | Lean proofs (FLT, ETH, zeta) |

## Added (25 crosslink cards)

Physics and mathematics: `x.physics.n4-nine-loop-hexagon`, `x.math.alpoge-claude-rh-lean`, `x.math.zeta-critical-line-proportion`, `x.math.flt-lean-complete`, `x.computing.eth-3sat-subexponential-claim`, `x.computing.llm-quantum-circuits`, `x.physics.tess-dwarf-planet-candidate`, `x.physics.uv-sky-map-inpainted`.

Biology and chemistry: `x.biology.prokaryotic-vault-structure`, `x.biology.scorpion-toxin-binders`, `x.biology.claude-conjectures-catalog`, `x.biology.genetic-code-flexibility-leads`, and the four leads Anthropic tested in its lab: `x.biology.fridge-rna-guided-nuclease`, `x.biology.ebg-galactosyl-hydroxylysine`, `x.biology.coral-restriction-enzymes`, `x.biology.animal-inteins`.

Minds and carers: `x.computing.llm-global-workspace`, `x.computing.llm-introspective-awareness`, `x.computing.llm-emotion-concepts`, `x.computing.llm-planning-ahead`, `x.computing.reasoning-says-less-than-it-uses`, `x.computing.alignment-faking`, `x.computing.reward-hacking-generalizes`, `x.computing.subliminal-trait-transfer`, `x.computing.agent-welfare-regard`.

Already in the atlas before this pass: `a.prog.hawking-page-weak-coupling-2026` and `a.prog.modular-bootstrap-spinless-2026` (the two black-hole results; this pass adds Anthropic's announcement as a source) and `a.idea.f-rh-hilbert-polya` (now linked to the RH card).

Ties to the chain (side `refs`): s09 planets (dwarf planet), s07 stars (UV map), s06 chemistry (quantum circuits), s11 life (vaults, conjectures, genetic code, FRIDGE, inteins, subliminal learning), s12 minds and expression (workspace, introspection, planning, reasoning faithfulness), s13 carers (emotions, alignment faking, reward hacking, welfare regard).

Labels: every card is CONJECTURE or ANALOGY-ONLY. Most results are company write-ups or preprints with no outside peer review yet. The four brain comparisons (workspace, emotions, planning, subliminal learning) are ANALOGY-ONLY, with what does and does not match listed.

## Left out, and why

- Claude Conjectures: 270 leads. Only the catalog, the genetic-code group (about 25 leads, one card) and the four lab-tested leads got cards. The rest are biology leads with no tie to the chain yet; add one when it is tested or touches a stage.
- Economics (Economic Index), policy, societal-impacts, engineering and security posts: not findings about nature or minds.
- Benchmarks and capability posts (BioMysteryBench, electronics design, drug development, protein design, biomolecular modeling, chemistry, scientific-computing and "vibe physics" posts, "Teaching AI to build scientific models"): they test Claude or describe methods and report no new fact about nature. The model-building post is a methods essay.
- Alignment blog posts that are safety tools, benchmarks or training methods (auditing agents, Petri, Bloom, classifiers, monitors, red-teaming, control): no claim about minds or care. Follow-ups on self-report (activation oracles, introspection adapters, natural-language autoencoders) are cited in the introspection card's notes.
- The persona selection model (2026-02) is an essay with no new measurement.
- Interpretability methods papers (circuit tracing, attention, interference weights, crosscoders, updates): tools, not findings about minds.

## Sources

32 new entries in `sources/sources.json`, each opened on 2026-12-19 (or the arXiv abstract read). Not opened: the bioRxiv preprints for vaults and Conjectures (the site refused the fetch); they are named in notes, not cited as sources.

## Second pass: Genome Gazing leads as untested cards (2026-12-19)

Sajjad asked for Genome Gazing leads to be added where a future link can be guessed, because progress elsewhere can later make a card viable. 40 more cards (`x.biology.gg<entry>-*`, plus `x.physics.gg233-slow-wave-mri-phase`), each citing its catalog page. Every card is CONJECTURE, its plain result says it is untested, and its notes give the guessed future link (basis: guess).

- Genetic code (27): entries 1, 4, 20, 30, 42, 43, 48, 66, 67, 72, 74, 81, 86, 89, 109, 118, 121, 127, 132, 180, 182, 191, 193, 199, 265, 291, 302. Each links to the s11 life link, the genetic-code group card and `a.idea.observe-knowingly-po-code-lock-in`. The guess: if these departures hold, the code is an evolving product, not a frozen accident.
- Origins and copying: 312 (giant RNA genome, tied to the error-threshold card), 277 (genome split into hundreds of circles), 175 (self-splicing spliceosomal intron, tied to RNA-first), 269 (miniature RNA polymerase), 27 (double modified-base DNA).
- Simple to complex cells (tied to the s12 minds link as the step before minds): 161 (X11 between archaea and eukaryotes), 181 (a new organelle in progress), 143 (circular 5S rRNA in Asgard archaea).
- Inheritance back-flow (records): 304 (RNA edits written into human DNA), 184 (guppy DNA editing), 300 (egg piRNAs copied into genomes), 321 (telomerase on mobile elements).
- Minds: 233 (MRI may see slow-wave neural currents directly, tied to the awareness-measure question).

The other ~280 entries had no link to a stage or card that could be guessed: immune genes, single enzymes, defence systems and lineage-specific oddities. Add one when it is tested or when a card appears that it would bear on.
