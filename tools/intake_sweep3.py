#!/usr/bin/env python3
"""Third intake sweep (2026-12-16): attempts still missing from the atlas, added with tools/intake_programs.py.

Each entry gets a program file with chain pointers (`explains`) and lineage, a rival or refinement card with a
plain-English block, set membership, a checked source and register rows, exactly as the first two sweeps did.
Sources were checked on 2026-12-16 against the arXiv API and Crossref (title and authors match the identifier).

Run from the repo root: python3 tools/intake_sweep3.py
Then: python3 -m verify && python3 -m verify.gen_stages --check
"""
from __future__ import annotations

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import intake_programs as ip  # noqa: E402

DATE = "2026-12-16"
ip.DATE = DATE
ip.PROPOSER = f"Claude (systematic sweep {DATE}; first draft, field owner to check)"
ip.SETS["fine"] = ("q.physics.fine-tuning", "fine-tuning")

TOE, QG, QM, REOPEN = ip.TOE, ip.QG, ip.QM, ip.REOPEN
HIER = "LHC and future-collider searches for the new states each mechanism needs near the weak scale, precision Higgs couplings, and the fate of the electroweak vacuum."
DM = "Direct-detection, collider and astrophysical searches matched to the candidate's mass and couplings, plus how dark matter clumps in small galaxies."
DE = "The expansion history from supernovae, baryon acoustic oscillations and the CMB: whether the dark-energy density stays constant or drifts, and how structure grows."
INFL = "The primordial gravitational-wave signal (tensor-to-scalar ratio), the tilt of the fluctuation spectrum and non-Gaussianity in CMB and large-scale-structure data."
BH = "Gravitational-wave echoes or ringdown departures from general relativity, and any calculation that settles whether information escapes in Hawking radiation."

S = [
    ("reg.autodidactic", "The Autodidactic Universe", 2021, "arxiv:2104.03902", ["Stephon Alexander", "William J. Cunningham", "Jaron Lanier", "Lee Smolin", "Stefan Stanojevic", "Michael W. Toomey", "Dave Wecker"]),
    ("reg.e11", "E_11 and M Theory", 2001, "arxiv:hep-th/0104081", ["P. West"]),
    ("reg.dft", "Double Field Theory", 2009, "arxiv:0904.4664", ["Chris Hull", "Barton Zwiebach"]),
    ("reg.two-time", "Survey of Two-Time Physics", 2000, "arxiv:hep-th/0008164", ["Itzhak Bars"]),
    ("reg.spinor-gravity", "Gravity from Spinors", 2003, "arxiv:hep-th/0307145", ["C. Wetterich"]),
    ("reg.gauge-higgs", "Dynamical mass generation by compact extra dimensions", 1983, "doi:10.1016/0370-2693(83)90170-3", ["Yutaka Hosotani"]),
    ("reg.mpp", "Standard Model Criticality Prediction: Top mass 173 +/- 5 GeV and Higgs mass 135 +/- 9 GeV", 1995, "arxiv:hep-ph/9511371", ["C. D. Froggatt", "H. B. Nielsen"]),
    ("reg.classical-scale-invariance", "Conformal Symmetry and the Standard Model", 2006, "arxiv:hep-th/0612165", ["Krzysztof A. Meissner", "Hermann Nicolai"]),
    ("reg.clockwork", "A Clockwork Theory", 2016, "arxiv:1610.07962", ["Gian F. Giudice", "Matthew McCullough"]),
    ("reg.nnaturalness", "Nnaturalness", 2016, "arxiv:1607.06821", ["Nima Arkani-Hamed", "Timothy Cohen", "Raffaele Tito D'Agnolo", "Anson Hook", "Hyung Do Kim", "David Pinner"]),
    ("reg.mirror-dm", "Mirror matter-type dark matter", 2004, "arxiv:astro-ph/0407623", ["R. Foot"]),
    ("reg.simp", "The SIMP Miracle", 2014, "arxiv:1402.5143", ["Yonit Hochberg", "Eric Kuflik", "Tomer Volansky", "Jay G. Wacker"]),
    ("reg.timescape", "Cosmic clocks, cosmic variance and cosmic averages", 2007, "arxiv:gr-qc/0702082", ["David L. Wiltshire"]),
    ("reg.coupled-quintessence", "Coupled Quintessence", 1999, "arxiv:astro-ph/9908023", ["Luca Amendola"]),
    ("reg.everpresent-lambda", "Everpresent Lambda", 2002, "arxiv:astro-ph/0209274", ["Maqbool Ahmed", "Scott Dodelson", "Patrick B. Greene", "Rafael Sorkin"]),
    ("reg.running-vacuum", "Cosmological constant and vacuum energy: old and new ideas", 2013, "arxiv:1306.1527", ["Joan Sola"]),
    ("reg.warm-inflation", "Warm Inflation", 1995, "arxiv:astro-ph/9509049", ["Arjun Berera"]),
    ("reg.axion-monodromy", "Monodromy in the CMB: Gravity Waves and String Inflation", 2008, "arxiv:0803.3085", ["Eva Silverstein", "Alexander Westphal"]),
    ("reg.planck-stars", "Planck stars", 2014, "arxiv:1401.6562", ["Carlo Rovelli", "Francesca Vidotto"]),
    ("reg.bh-final-state", "The black hole final state", 2003, "arxiv:hep-th/0310281", ["Gary T. Horowitz", "Juan Maldacena"]),
    ("reg.nonviolent-nonlocality", "Nonviolent nonlocality", 2012, "arxiv:1211.7070", ["Steven B. Giddings"]),
    ("reg.carroll-chen", "Spontaneous Inflation and the Origin of the Arrow of Time", 2004, "arxiv:hep-th/0410270", ["Sean M. Carroll", "Jennifer Chen"]),
    ("reg.montevideo", "The Montevideo interpretation of quantum mechanics: frequently asked questions", 2009, "arxiv:0905.4402", ["Rodolfo Gambini", "Jorge Pullin"]),
    ("reg.thermal-interpretation", "Foundations of quantum physics I. A critique of the tradition", 2019, "arxiv:1902.10778", ["Arnold Neumaier"]),
    ("reg.spekkens-toy", "In defense of the epistemic view of quantum states: a toy theory", 2004, "arxiv:quant-ph/0401052", ["Robert W. Spekkens"]),
]

# slug, title, statement, area, set, refines, verdict, source, by, changes_if, fringe, note
I = [
    ("autodidactic", "Autodidactic universe", "The laws of physics are not fixed but are learned: the universe updates its own laws by a process like machine learning, mapped onto matrix models of gauge fields and gravity.", "unification", "toe", None, "NOT-TESTABLE-YET", "reg.autodidactic", "Alexander et al. 2021", TOE, False,
     "GUESS: placed in the TOE set as a proposal about where all laws come from; it could instead sit with the fine-tuning answers."),
    ("e11", "E11 symmetry of M-theory (West)", "M-theory is governed by the very large Kac-Moody symmetry E11, from which eleven-dimensional supergravity and the other maximal supergravities follow as non-linear realisations.", "quantum-gravity", "qg", "x.attempt.string-theory", "OPEN", "reg.e11", "West 2001", QG, False, ""),
    ("dft", "Double field theory", "String theory's T-duality made manifest by doubling the coordinates of spacetime, one set for momentum and one for winding, with a constraint that removes the extra ones; extended to exceptional field theory for M-theory.", "quantum-gravity", "qg", "x.attempt.string-theory", "OPEN", "reg.dft", "Hull & Zwiebach 2009", QG, False, ""),
    ("two-time", "Two-time physics (Bars)", "The world is a shadow of a deeper theory with two time dimensions and four space dimensions; a gauge symmetry in phase space removes the extra dimensions and links many apparently different one-time systems.", "unification", "toe", None, "OPEN", "reg.two-time", "Bars 2000", TOE, False, ""),
    ("spinor-gravity", "Spinor gravity (Wetterich)", "Spacetime's metric is not fundamental but a composite of fermion (spinor) fields; gravity emerges from a theory of spinors alone.", "quantum-gravity", "emerge", None, "OPEN", "reg.spinor-gravity", "Wetterich 2003", QG, False, ""),
    ("gauge-higgs", "Gauge-Higgs unification", "The Higgs field is the extra-dimensional part of a gauge field, so its mass is protected by gauge symmetry and generated by the Hosotani mechanism of Wilson lines around compact dimensions.", "bsm", "hier", None, "OPEN", "reg.gauge-higgs", "Hosotani 1983", HIER, False, ""),
    ("mpp", "Multiple point principle (Froggatt–Nielsen)", "Nature chooses couplings so that the Higgs potential has two degenerate vacua; with no new physics up to the Planck scale this fixes the top and Higgs masses.", "bsm", "fine", None, "OPEN", "reg.mpp", "Froggatt & Nielsen 1995", HIER, False,
     "Verdict to be checked: the measured Higgs mass sits close to, but not exactly on, the boundary of vacuum stability; how close depends on the top mass."),
    ("classical-scale-invariance", "Classical scale invariance (conformal Standard Model)", "The Standard Model plus a few fields has no mass terms at all; the weak scale appears by quantum effects (dimensional transmutation), which removes the hierarchy problem's quadratic sensitivity.", "bsm", "hier", None, "OPEN", "reg.classical-scale-invariance", "Meissner & Nicolai 2006", HIER, False, ""),
    ("clockwork", "Clockwork mechanism", "A chain of fields with nearest-neighbour couplings produces exponentially small couplings, and so large scale hierarchies, from parameters of order one.", "bsm", "hier", None, "OPEN", "reg.clockwork", "Giudice & McCullough 2016", HIER, False, ""),
    ("nnaturalness", "Nnaturalness", "Many copies of the Standard Model exist with different Higgs mass terms; a reheaton field mostly heats the sector with the lightest Higgs, which is ours.", "bsm", "hier", None, "OPEN", "reg.nnaturalness", "Arkani-Hamed et al. 2016", HIER, False, ""),
    ("mirror-dm", "Mirror matter dark matter", "Every Standard Model particle has a mirror partner with opposite handedness; mirror atoms, interacting with us mainly through gravity and kinetic mixing, are the dark matter.", "dark-matter", "dm", None, "OPEN", "reg.mirror-dm", "Foot 2004", DM, False, ""),
    ("simp", "Strongly interacting massive particles (SIMP)", "Dark matter freezes out through three-to-two self-annihilations inside a strongly coupled hidden sector, which points to masses well below the weak scale and strong self-interactions.", "dark-matter", "dm", None, "OPEN", "reg.simp", "Hochberg et al. 2014", DM, False, ""),
    ("timescape", "Timescape cosmology (Wiltshire)", "Clocks in dense galaxies and in empty voids tick at different rates; averaging over this lumpiness makes the expansion only appear to accelerate, with no dark energy.", "dark-energy", "de", "x.attempt.backreaction", "OPEN", "reg.timescape", "Wiltshire 2007", DE, False, ""),
    ("coupled-quintessence", "Coupled quintessence (interacting dark energy)", "Dark energy is a scalar field that exchanges energy with dark matter, so the two dark components do not evolve independently.", "dark-energy", "de", "x.attempt.quintessence", "OPEN", "reg.coupled-quintessence", "Amendola 1999", DE, False, ""),
    ("everpresent-lambda", "Everpresent Lambda (causal sets)", "In causal set theory the cosmological constant fluctuates around zero with a size set by the number of spacetime elements, so at every epoch it is about as large as the matter density.", "dark-energy", "de", "x.physics.de-rival-evolving-w", "OPEN", "reg.everpresent-lambda", "Ahmed et al. 2002", DE, False, ""),
    ("running-vacuum", "Running vacuum model", "The vacuum energy density is not constant but runs slowly with the expansion rate, as quantum corrections in curved spacetime suggest.", "dark-energy", "de", "x.physics.de-rival-evolving-w", "OPEN", "reg.running-vacuum", "Solà 2013", DE, False, ""),
    ("warm-inflation", "Warm inflation", "The inflaton loses energy to radiation during inflation, so the universe stays warm and the seeds of structure come from thermal rather than purely quantum fluctuations; no separate reheating is needed.", "cosmology", "origin", None, "OPEN", "reg.warm-inflation", "Berera 1995", INFL, False, ""),
    ("axion-monodromy", "Axion monodromy inflation", "In string theory an axion's potential unwinds over many turns, giving large-field inflation with a controlled potential and a sizeable primordial gravitational-wave signal.", "cosmology", "origin", None, "OPEN", "reg.axion-monodromy", "Silverstein & Westphal 2008", INFL, False,
     "Verdict to be checked: limits on primordial gravitational waves press on the simplest (linear) version; the model family has other potentials."),
    ("planck-stars", "Planck stars (Rovelli–Vidotto)", "Collapsing matter in a black hole stops at Planck density and bounces, by loop quantum gravity effects; seen from outside, the black hole later turns into a white hole and releases what fell in.", "black-holes", "bh", None, "OPEN", "reg.planck-stars", "Rovelli & Vidotto 2014", BH, False, ""),
    ("bh-final-state", "Black-hole final-state proposal (Horowitz–Maldacena)", "A boundary condition at the black-hole singularity acts like a quantum teleportation step, so information that falls in is carried out in the Hawking radiation without breaking unitarity outside.", "black-holes", "bh", None, "OPEN", "reg.bh-final-state", "Horowitz & Maldacena 2003", BH, False, ""),
    ("nonviolent-nonlocality", "Nonviolent nonlocality (Giddings)", "Information leaves a black hole through gentle nonlocal couplings that reach beyond the horizon, without a firewall or large deviations from the classical geometry.", "black-holes", "bh", None, "OPEN", "reg.nonviolent-nonlocality", "Giddings 2012", BH, False, ""),
    ("carroll-chen", "Spontaneous inflation and two-headed time (Carroll–Chen)", "Baby universes nucleate from a high-entropy de Sitter background in both time directions, so the arrow of time needs no special low-entropy start; it points away from the nucleation in each direction.", "cosmology", "init", None, "NOT-TESTABLE-YET", "reg.carroll-chen", "Carroll & Chen 2004", INFL, False, ""),
    ("montevideo", "Montevideo interpretation", "Measurements need real physical clocks and rulers; their limited accuracy, set by gravity, makes interference between macroscopic alternatives undetectable in principle, giving definite outcomes.", "quantum-foundations", "qm", None, "OPEN", "reg.montevideo", "Gambini & Pullin 2009", QM, False, ""),
    ("thermal-interpretation", "Thermal interpretation (Neumaier)", "Quantum expectation values are the real properties of a system, as in thermodynamics; measurement results are uncertain readings of these values, and Born's rule holds only in idealised cases.", "quantum-foundations", "qm", None, "OPEN", "reg.thermal-interpretation", "Neumaier 2019", QM, False, ""),
    ("spekkens-toy", "Epistemic view of quantum states (Spekkens toy theory)", "A quantum state is a state of knowledge about an underlying reality; a toy theory with a limit on what can be known reproduces many quantum effects (no-cloning, teleportation, interference).", "quantum-foundations", "qm", None, "OPEN", "reg.spekkens-toy", "Spekkens 2004", QM, False,
     "The toy theory itself is local and non-contextual, so it does not reproduce Bell violations; the card is about the epistemic view it argues for, which the PBR theorem constrains."),
]

C3 = f"Claude, third sweep {DATE} (first draft; field owner to check). "
LIN = {
    "autodidactic": [{"type": "descends-from", "to": "a.prog.cns", "basis": "guess", "note": C3 + "Smolin is a co-author and both ask how laws could change and be selected; treating that as descent is the guess."}],
    "e11": [{"type": "descends-from", "to": "a.prog.sugra-11d", "basis": "standard", "note": C3 + "West builds E11 from the symmetries of eleven-dimensional supergravity."}],
    "dft": [{"type": "descends-from", "to": "a.prog.string-theory", "basis": "standard", "note": C3 + "It is the field theory of string T-duality."}],
    "spinor-gravity": [{"type": "shares-prediction", "to": "a.prog.induced-gravity", "basis": "guess", "prediction": "The metric and Newton's constant come out of a more basic matter theory", "note": C3 + "Both make gravity a derived quantity; the shared claim is the guess."}],
    "gauge-higgs": [{"type": "descends-from", "to": "a.prog.kaluza-klein", "basis": "standard", "note": C3 + "The Higgs is a component of a higher-dimensional gauge field, the Kaluza-Klein idea applied to the Higgs."}],
    "classical-scale-invariance": [{"type": "shares-prediction", "to": "a.prog.agravity", "basis": "guess", "prediction": "All masses are generated dynamically from a theory with no mass terms", "note": C3 + "Agravity extends the same no-mass-term idea to gravity."}],
    "timescape": [{"type": "descends-from", "to": "a.prog.backreaction", "basis": "standard", "note": C3 + "Timescape is a specific model of the backreaction of lumpy matter on the average expansion."}],
    "coupled-quintessence": [{"type": "descends-from", "to": "a.prog.quintessence", "basis": "standard", "note": C3 + "Quintessence with a coupling to dark matter."}],
    "everpresent-lambda": [{"type": "descends-from", "to": "a.prog.causal-sets", "basis": "standard", "note": C3 + "Ahmed, Dodelson, Greene and Sorkin derive it from causal set theory."}],
    "running-vacuum": [{"type": "descends-from", "to": "a.prog.lambda", "basis": "guess", "note": C3 + "A cosmological constant that slowly changes; reading that as descent from the constant is the guess."}],
    "warm-inflation": [{"type": "descends-from", "to": "a.prog.new-inflation", "basis": "guess", "note": C3 + "It keeps slow-roll inflation and adds dissipation into radiation; which inflation model it grew from is the guess."}],
    "axion-monodromy": [{"type": "descends-from", "to": "a.prog.natural-inflation", "basis": "standard", "note": C3 + "An axion inflaton as in natural inflation, with the shift symmetry broken by branes or fluxes so the field can travel far."}],
    "planck-stars": [{"type": "descends-from", "to": "a.prog.lqc-bounce", "basis": "standard", "note": C3 + "The bounce at Planck density is the loop-cosmology bounce applied to a collapsing star."}],
    "bh-final-state": [],
    "nonviolent-nonlocality": [{"type": "descends-from", "to": "a.prog.complementarity", "basis": "guess", "note": C3 + "Giddings offers it as a successor to complementarity after the firewall argument; descent is the guess."}],
    "carroll-chen": [{"type": "descends-from", "to": "a.prog.eternal-inflation", "basis": "standard", "note": C3 + "Universes nucleate as in eternal inflation, from a de Sitter background."}],
    "montevideo": [{"type": "descends-from", "to": "a.prog.problem-of-time", "basis": "guess", "note": C3 + "It grew from Gambini and Pullin's work on relational time in quantum gravity; descent is the guess."}],
    "thermal-interpretation": [],
    "spekkens-toy": [{"type": "shares-prediction", "to": "a.prog.qbism", "basis": "guess", "prediction": "The quantum state describes knowledge or belief, not the world itself", "note": C3 + "Both read the state epistemically; Spekkens assumes an underlying reality and QBism does not."}],
    "autodidactic-x": [],
}
LIN.pop("autodidactic-x")

EXP = {
    "autodidactic": [("s00.rules", "Says the bottom rules are not fixed but are learned by the universe over time.", "in-record")],
    "e11": [("dimensions", "Starts from eleven-dimensional supergravity and its symmetries, so the number of dimensions comes out of the symmetry.", "guess")],
    "dft": [("dimensions", "Doubles the coordinates of spacetime and then removes half by a constraint.", "in-record")],
    "two-time": [("dimensions", "Puts the world in four space and two time dimensions, with the extra ones removed by a gauge symmetry.", "in-record")],
    "spinor-gravity": [("s03.orbits-atoms-gravity", "Builds gravity out of spinor fields instead of taking the metric as given.", "guess")],
    "gauge-higgs": [("weak-scale", "Protects the Higgs mass, and so the weak scale, by making the Higgs part of a gauge field.", "in-record")],
    "mpp": [("weak-scale", "Fixes the Higgs and top masses by asking for two equal vacua.", "in-record")],
    "classical-scale-invariance": [("weak-scale", "Generates the weak scale by quantum effects in a theory with no mass terms.", "in-record")],
    "clockwork": [("weak-scale", "Makes a very large gap between scales from a chain of ordinary-sized couplings.", "in-record")],
    "nnaturalness": [("weak-scale", "Our weak scale is small because our copy of the Standard Model is the one with the lightest Higgs.", "in-record")],
    "mirror-dm": [("s07g.galaxies", "Supplies the dark matter that galaxies form in.", "guess")],
    "simp": [("s07g.galaxies", "Supplies dark matter whose self-interactions would change the cores of small galaxies.", "guess")],
    "timescape": [("cosmological-constant", "Explains the apparent speed-up with no dark energy, from clocks running differently in voids and in galaxies.", "in-record")],
    "coupled-quintessence": [("cosmological-constant", "Replaces the constant with a field that also trades energy with dark matter.", "in-record")],
    "everpresent-lambda": [("cosmological-constant", "Makes the constant a fluctuating quantity whose size tracks the matter density at every epoch.", "in-record")],
    "running-vacuum": [("cosmological-constant", "Lets the vacuum energy change slowly with the expansion rate.", "in-record")],
    "warm-inflation": [("fluctuation-amplitude", "Seeds structure from thermal fluctuations during inflation.", "in-record")],
    "axion-monodromy": [("fluctuation-amplitude", "Sets the early ripples by a long-travelling axion inflaton, with a large gravitational-wave share.", "in-record")],
    "carroll-chen": [("arrow", "Gives the arrow of time without a special low-entropy start: it points away from the birth of each baby universe.", "in-record")],
}

EV = "The atlas did not test this itself. The entry rests on one checked source{s}, and the verdict is the state of the published literature as of the sweep of " + DATE + "."
W3 = f"Claude (first draft, {DATE}; field owner to check)"
WH = "New particles or effects tied to this mechanism near the weak scale would support it; their absence at the next colliders, or a different reason for the light Higgs, would count against it."
WDM = "A detection with the mass and couplings it expects would support it; searches that rule out its range, or small-galaxy data that clash with it, would count against it."
WDE = "Precise maps of how fast the universe expands and how structure grows would favour it if dark energy shows the drift it expects, and count against it if a plain constant fits as well."
WIN = "The strength of primordial gravitational waves and the fine pattern of the early ripples in the cosmic background can favour it or count against it."
WBH = "There is no direct test yet; a calculation that settles how information leaves black holes, or signs such as echoes in gravitational-wave signals, could favour it or count against it."
WQM = "Most readings of quantum theory predict the same results; it would gain or lose ground through tests where it differs from standard quantum theory, if any can be found, or through how well it handles open puzzles."
P = {
    "autodidactic": ("The autodidactic universe proposes that the laws of physics learn and change, like a learning machine.",
        "Alexander, Smolin and colleagues suggest the universe updates its own laws by a process similar to machine learning, and map this onto known models of gauge fields and gravity.",
        EV.format(s=", the paper by Alexander and co-authors"), "Not testable yet: the paper sets out a framework, not a prediction we could measure now.", ip.WCM_TOE,
        "It offers an answer to where the laws come from, which most theories of everything take as given."),
    "e11": ("West proposes that M-theory is controlled by a very large symmetry called E11.",
        "West argues that a huge infinite-dimensional symmetry, E11, underlies M-theory, and that the known supergravity theories follow from it.",
        EV.format(s=", West's paper"), "Open: it reproduces known supergravity theories, but no measurement tests it yet.", ip.WCM_QG,
        "If right, the shape of the deepest theory would be fixed by one symmetry."),
    "dft": ("Double field theory doubles the coordinates of spacetime to make a hidden symmetry of strings visible.",
        "Strings can wind around curled-up dimensions as well as move along them. Hull and Zwiebach give each direction a partner coordinate for winding, which makes the swap between the two (T-duality) a built-in symmetry.",
        EV.format(s=", the paper by Hull and Zwiebach"), "Open: it is a reformulation inside string theory and makes no separate tested prediction.", ip.WCM_QG,
        "It suggests spacetime itself may be a derived notion in string theory."),
    "two-time": ("Two-time physics says our world is a shadow of one with two time dimensions.",
        "Bars proposes a deeper theory with four space and two time dimensions. A symmetry removes the extra ones, and different shadows give many different-looking systems we already know.",
        EV.format(s=", Bars' survey"), "Open: no measurement has tested it.", ip.WCM_TOE,
        "It ties together systems that look unrelated, and asks whether our one time is the whole story."),
    "spinor-gravity": ("Spinor gravity builds spacetime's geometry out of matter fields alone.",
        "Wetterich suggests that the metric, the object that measures distances in spacetime, is not basic but is made from fermion fields.",
        EV.format(s=", Wetterich's paper"), "Open: no measurement has tested it.", ip.WCM_QG,
        "It is one of several attempts to make gravity come out of something more basic."),
    "gauge-higgs": ("Gauge-Higgs unification makes the Higgs part of a force field in extra dimensions.",
        "If there are extra curled-up dimensions, part of a force field pointing along them looks like a Higgs to us. Its mass is then protected by the force's symmetry, which helps keep it light.",
        EV.format(s=", Hosotani's paper"), "Open: it predicts new heavy states that colliders have not found yet.", WH,
        "It is a concrete way to explain why the Higgs is so light."),
    "mpp": ("The multiple point principle says nature tunes itself so the Higgs field has two equal lowest-energy states.",
        "Froggatt and Nielsen proposed that the couplings sit where two vacua have the same energy. If no new physics appears up to the Planck scale, this fixes the masses of the Higgs and the top quark.",
        EV.format(s=", the paper by Froggatt and Nielsen"), "Open: the measured Higgs mass lies close to the value this idea favours, and how close depends on the top-quark mass.", WH,
        "It predicted a Higgs mass near the one later seen, from a simple principle."),
    "classical-scale-invariance": ("A Standard Model with no built-in masses could make the weak scale by quantum effects alone.",
        "Meissner and Nicolai start from a version of the Standard Model with no mass terms. Quantum effects then generate the weak scale, as they generate the proton's mass in the strong force.",
        EV.format(s=", the paper by Meissner and Nicolai"), "Open: it needs extra fields that have not been seen.", WH,
        "It offers a way around the hierarchy problem without supersymmetry."),
    "clockwork": ("The clockwork mechanism makes huge differences in scale from a chain of ordinary parts.",
        "Giudice and McCullough link many fields in a chain. Each step shrinks a coupling a little, so a long chain gives a very small coupling without any very small input.",
        EV.format(s=", their paper"), "Open: no measurement has found its chain of states.", WH,
        "It shows how big hierarchies could arise naturally, which bears on why gravity is so weak."),
    "nnaturalness": ("Nnaturalness says there are many copies of the Standard Model, and we live in the one with the lightest Higgs.",
        "Arkani-Hamed and colleagues propose many copies with different Higgs masses. A field that decays mostly into the copy with the lightest Higgs makes that copy dominate.",
        EV.format(s=", their paper"), "Open: it predicts small effects of the other copies in cosmology that have not been seen.", WH,
        "It is a new kind of answer to why the weak scale is so low."),
    "mirror-dm": ("Mirror matter says dark matter is a hidden mirror copy of ordinary matter.",
        "Every ordinary particle would have a mirror partner with the opposite handedness. Mirror atoms would feel us mainly through gravity, and would be the dark matter.",
        EV.format(s=", Foot's paper"), "Open: no mirror particle has been detected.", WDM,
        "It would restore a left-right balance to nature and explain dark matter at once."),
    "simp": ("SIMPs are dark matter particles that interact strongly with each other.",
        "Hochberg and colleagues propose that dark matter's amount was set by three dark particles turning into two, inside a strongly interacting hidden sector.",
        EV.format(s=", their paper"), "Open: no detection yet.", WDM,
        "It points dark-matter searches toward lighter particles than the usual candidates."),
    "timescape": ("Timescape cosmology says the universe only seems to speed up because clocks tick differently in voids and galaxies.",
        "Wiltshire argues that in a lumpy universe clocks in empty voids and in dense galaxies drift apart. Averaging over this makes the expansion look like it is speeding up, with no dark energy needed.",
        EV.format(s=", Wiltshire's paper"), "Open: supernova analyses disagree on whether it fits as well as a cosmological constant.", WDE,
        "If right, dark energy would not be needed at all."),
    "coupled-quintessence": ("Coupled quintessence lets dark energy trade energy with dark matter.",
        "Amendola proposes that dark energy is a slowly changing field that is coupled to dark matter, so the two dark parts of the universe affect each other.",
        EV.format(s=", Amendola's paper"), "Open: data allow a small coupling but do not require one.", WDE,
        "It would tie the two biggest unknowns in cosmology together."),
    "everpresent-lambda": ("Everpresent Lambda says the cosmological constant fluctuates, as causal set theory suggests.",
        "Ahmed, Dodelson, Greene and Sorkin argue that in a spacetime made of discrete elements, the cosmological constant flickers around zero, and its typical size today comes out close to what is seen.",
        EV.format(s=", their paper"), "Open: simple versions struggle to fit all cosmological data, and the model is still being developed.", WDE,
        "It is one of the few approaches that estimates the size of dark energy instead of fitting it."),
    "running-vacuum": ("The running vacuum model says the energy of empty space changes slowly as the universe expands.",
        "Solà and others argue that quantum effects in an expanding universe make the vacuum energy depend on the expansion rate, so it drifts slowly over time.",
        EV.format(s=", Solà's review"), "Open: some fits prefer a small drift, others do not.", WDE,
        "It links the cosmological constant to quantum field theory in curved spacetime."),
    "warm-inflation": ("Warm inflation keeps the universe warm while it inflates.",
        "Berera proposes that the field driving inflation keeps turning some of its energy into radiation, so the seeds of galaxies come from heat-driven fluctuations.",
        EV.format(s=", Berera's paper"), "Open: it fits current data in some versions.", WIN,
        "It removes the need for a separate reheating stage after inflation."),
    "axion-monodromy": ("Axion monodromy is a string-theory model of inflation that predicts strong primordial gravitational waves.",
        "Silverstein and Westphal show how an axion field in string theory can wind around many times, giving inflation over a long field range and a large gravitational-wave signal.",
        EV.format(s=", their paper"), "Open: limits on primordial gravitational waves press on its simplest version.", WIN,
        "It is one of the few inflation models built inside string theory with a clear test."),
    "planck-stars": ("Planck stars are black holes whose insides bounce and later turn into white holes.",
        "Rovelli and Vidotto propose that collapsing matter stops at the Planck density and bounces, because of loop quantum gravity. From outside this takes a very long time, and then the black hole releases what fell in.",
        EV.format(s=", their paper"), "Open: no signal from a bouncing black hole has been seen.", WBH,
        "It offers a way out of the information puzzle and the singularity at once."),
    "bh-final-state": ("The final-state proposal says a rule at the black hole's centre sends information back out.",
        "Horowitz and Maldacena propose a condition at the singularity that works like quantum teleportation, so what falls in is copied out in the Hawking radiation.",
        EV.format(s=", their paper"), "Open: it is debated whether it can work without other problems.", WBH,
        "It is one of the concrete answers to the black-hole information puzzle."),
    "nonviolent-nonlocality": ("Nonviolent nonlocality lets information leak gently out of black holes.",
        "Giddings proposes small nonlocal effects that reach just beyond the horizon and carry information out, without a wall of fire at the horizon.",
        EV.format(s=", Giddings' paper"), "Open: it may leave marks in gravitational waves from black holes, not seen so far.", WBH,
        "It is a candidate answer to the information puzzle that could be tested with black-hole observations."),
    "carroll-chen": ("Carroll and Chen explain the arrow of time without a special low-entropy beginning.",
        "Baby universes keep appearing from a high-entropy empty space, in both time directions. In each, time's arrow points away from its birth, so no special start is needed.",
        EV.format(s=", their paper"), "Not testable yet: it makes no prediction we could check now.", "A test that tells universes born this way from one with a special beginning would favour it or count against it; none exists yet.",
        "It tries to explain why the past and future differ, a gap in most theories."),
    "montevideo": ("The Montevideo interpretation says real clocks and rulers make quantum outcomes definite.",
        "Gambini and Pullin argue that because clocks and rulers are physical and limited by gravity, interference between big alternatives can never be detected, so outcomes are effectively definite.",
        EV.format(s=", their paper"), "Open: it predicts tiny departures from standard quantum theory that are far too small to test now.", WQM,
        "It ties the measurement problem to gravity and time."),
    "thermal-interpretation": ("The thermal interpretation reads quantum theory like thermodynamics.",
        "Neumaier proposes that quantum averages are the real properties of things, and that measurements are uncertain readings of them, as with temperature.",
        EV.format(s=", Neumaier's paper"), "Open: it aims to match standard quantum predictions, so no test separates it yet.", WQM,
        "It offers a reading of quantum theory with no special role for observers."),
    "spekkens-toy": ("The epistemic view says a quantum state is knowledge about reality, not reality itself.",
        "Spekkens builds a toy theory where there is a limit on what can be known, and many quantum effects appear, such as no-cloning and teleportation.",
        EV.format(s=", Spekkens' paper"), "Open: the toy theory reproduces many quantum effects but not all, and later theorems limit how far this view can go.", WQM,
        "It shows how much of quantum strangeness can come from limited knowledge alone."),
}

ip.NEW_SOURCES = S
ip.INTAKE = I
ip.LINEAGE = LIN
ip.EXPLAINS = EXP
ip.PLAIN = P
ip.WRITTEN_BY = {k: W3 for k in P}

if __name__ == "__main__":
    ip.main()
