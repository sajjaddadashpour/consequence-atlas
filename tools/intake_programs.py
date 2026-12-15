#!/usr/bin/env python3
"""Add outside attempts (a.prog.*) plus their rival-set cards in one pass.

Stopgap for the register generator (build_register.py / register_data.py), which
lives outside this repo. For each entry in INTAKE below it writes, idempotently:

- atlas/attempts/programs/<slug>.yaml
- atlas/crosslinks/physics__physics__attempt-<slug>.yaml (set member, or a
  related refinement of an existing card with no rival_set, like x.attempt.wolfram)
- the new id in `rivals` (and the question card's a.refs) of every member of its set
- a source row in sources/attempts-register.json (verified sources only)
- a row in atlas/attempts/register.csv, REGISTER.md and README.md

Run from the repo root: python3 tools/intake_programs.py
Then: python3 -m verify && python3 -m verify.gen_stages --check
"""
from __future__ import annotations

import csv
import io
import json
import re
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
PROG = ROOT / "atlas/attempts/programs"
XL = ROOT / "atlas/crosslinks"
SRC = ROOT / "sources/attempts-register.json"
CSV = ROOT / "atlas/attempts/register.csv"
REG_MD = ROOT / "atlas/attempts/REGISTER.md"
README = ROOT / "atlas/attempts/README.md"

DATE = "2026-12-15"
PROPOSER = f"Claude (systematic sweep {DATE}; first draft, field owner to check)"

REOPEN = "A replicated result reversing the killing evidence named in the statement would reopen it (to OPEN, never straight to ESTABLISHED)."
TOE = "Must reproduce the SM + GR and predict something new and checkable; most wholesale proposals currently fail reproduction or make no novel prediction."
QG = "No direct Planck-scale probe; discriminators are low-energy remnants: Lorentz-violation bounds, spectral-dimension running, BH-entropy log corrections, primordial tensor/non-Gaussianity signatures."
QM = "Most interpretations are empirically equivalent; only collapse models (and some superdeterministic models) make different predictions: spontaneous-heating / X-ray emission bounds, large-mass interferometry, Wigner's-friend-type experiments."
GUT = "Proton decay lifetimes (Super-K, Hyper-K, DUNE), gauge-coupling running with or without new states, magnetic-monopole searches."

# set short name -> (rival_set, question card, other card, relation)
SETS = {
    "classical": ("q.physics.classical-gravity-unification", "classical-gravity-unification"),
    "toe": ("q.physics.unified-theory", "unified-theory"),
    "qg": ("q.physics.quantum-gravity-uv", "quantum-gravity-uv"),
    "qm": ("q.physics.quantum-measurement", "quantum-measurement"),
    "gut": ("q.physics.gauge-unification", "gauge-unification"),
    "emerge": ("q.physics.gravity-emergence", "gravity-emergence"),
}

# Sources checked on 2026-12-15 (arXiv abstract pages, Crossref works API, Springer page):
# title and first author confirmed against the identifier.
NEW_SOURCES = [
    ("reg.kelvin-vortex-atom", "II. On vortex atoms", 1867, "doi:10.1080/14786446708639836", ["William Thomson"]),
    ("reg.born-infeld", "Foundations of the new field theory", 1934, "doi:10.1098/rspa.1934.0059", ["Max Born", "L. Infeld"]),
    ("reg.einstein-rosen-particle", "The Particle Problem in the General Theory of Relativity", 1935, "doi:10.1103/PhysRev.48.73", ["A. Einstein", "N. Rosen"]),
    ("reg.geometrodynamics", "Classical physics as geometry", 1957, "doi:10.1016/0003-4916(57)90049-0", ["Charles W. Misner", "John A. Wheeler"]),
    ("reg.goenner-uft-2", "On the History of Unified Field Theories. Part II. (ca. 1930 - ca. 1965)", 2014, "doi:10.12942/lrr-2014-5", ["Hubert F. M. Goenner"]),
    ("reg.heisenberg-spinor", "On the Nonlinear Spinor Theory of Elementary Particles", 1966, "doi:10.1007/978-3-7091-5566-0_2", ["H. P. Dürr"]),
    ("reg.tgd", "About the construction of p-adic QFT limit of TGD", 1995, "arxiv:hep-ph/9510361", ["Matti Pitkänen"]),
    ("reg.process-physics", "Process Physics: Inertia, Gravity and the Quantum", 2001, "arxiv:gr-qc/0110117", ["Reginald T. Cahill"]),
    ("reg.scale-relativity", "Scale relativity and fractal space-time: theory and applications", 2008, "arxiv:0812.3857", ["Laurent Nottale"]),
    ("reg.octonions", "SU(3)_C x SU(2)_L x U(1)_Y (x U(1)_X) as a symmetry of division algebraic ladder operators", 2018, "arxiv:1806.00612", ["C. Furey"]),
    ("reg.helon", "A topological model of composite preons", 2005, "arxiv:hep-ph/0503213", ["Sundance O. Bilson-Thompson"]),
    ("reg.schmidhuber", "A Computer Scientist's View of Life, the Universe, and Everything", 1999, "arxiv:quant-ph/9904050", ["Juergen Schmidhuber"]),
    ("reg.regge-calculus", "General relativity without coordinates", 1961, "doi:10.1007/BF02733251", ["T. Regge"]),
    ("reg.snyder", "Quantized Space-Time", 1947, "doi:10.1103/PhysRev.71.38", ["Hartland S. Snyder"]),
    ("reg.wheeler-dewitt", "Quantum Theory of Gravity. I. The Canonical Theory", 1967, "doi:10.1103/PhysRev.160.1113", ["Bryce S. DeWitt"]),
    ("reg.perturbative-qg", "The ultraviolet behavior of Einstein gravity", 1986, "doi:10.1016/0550-3213(86)90193-8", ["Marc H. Goroff", "Augusto Sagnotti"]),
    ("reg.higher-spin", "Consistent equations for interacting gauge fields of all spins in 3+1 dimensions", 1990, "doi:10.1016/0370-2693(90)91400-6", ["M. A. Vasiliev"]),
    ("reg.heterotic", "Heterotic String", 1985, "doi:10.1103/PhysRevLett.54.502", ["David J. Gross", "Jeffrey A. Harvey", "Emil Martinec", "Ryan Rohm"]),
    ("reg.ikkt", "A Large-N Reduced Model as Superstring", 1996, "arxiv:hep-th/9612115", ["N. Ishibashi", "H. Kawai", "Y. Kitazawa", "A. Tsuchiya"]),
    ("reg.tensor-network-spacetime", "Entanglement Renormalization and Holography", 2009, "arxiv:0905.1317", ["Brian Swingle"]),
    ("reg.invariant-set", "The Invariant Set Postulate: A New Geometric Framework for the Foundations of Quantum Theory and the Role Played by Gravity", 2008, "arxiv:0812.1148", ["T. N. Palmer"]),
    ("reg.trace-dynamics", "Statistical Dynamics of Global Unitary Invariant Matrix Models as Pre-Quantum Mechanics", 2002, "arxiv:hep-th/0206120", ["Stephen L. Adler"]),
    ("reg.many-interacting-worlds", "Quantum phenomena modelled by interactions between many classical worlds", 2014, "arxiv:1402.6144", ["Michael J. W. Hall", "D.-A. Deckert", "Howard M. Wiseman"]),
    ("reg.sed", "Random electrodynamics: The theory of classical electrodynamics with classical electromagnetic zero-point radiation", 1975, "doi:10.1103/PhysRevD.11.790", ["Timothy H. Boyer"]),
    ("reg.trinification", "Triplicated Trinification", 2003, "arxiv:hep-ph/0302168", ["S. Willenbrock"]),
    ("reg.e6-gut", "A universal gauge theory model based on E6", 1976, "doi:10.1016/0370-2693(76)90417-2", ["F. Gürsey", "P. Ramond", "P. Sikivie"]),
]

# slug, title, statement, area, set, refines (card id or None), verdict, source id, by, changes_if, fringe, note
# "note" records judgement calls (GUESS: ...) that a reviewer should check.
INTAKE = [
    # --- classical (pre-quantum) unification -------------------------------------------------
    ("kelvin-vortex-atom", "Kelvin vortex atom", "Atoms are knotted vortex rings in a perfect-fluid aether, chemical species being knot types; abandoned once the aether and the electron/nucleus picture of the atom went the other way.", "unification", "classical", None, "KILLED", "reg.kelvin-vortex-atom", "Thomson 1867", REOPEN, False,
     "GUESS: placed in the classical-unification set (closest fit; it is a theory of matter from one continuum rather than gravity-EM unification). Its knot tables (Tait) survive in knot theory."),
    ("mie-1912", "Mie nonlinear electrodynamics", "The electron as a stable lump of a nonlinear electromagnetic field (first field theory of matter, 1912); no stable charged solutions with the right properties, gravity not unified.", "unification", "classical", None, "KILLED", "reg.einstein-uft", "Goenner 2004", REOPEN, False,
     "Primary paper (Mie 1912, Ann. Phys. 342, 511; doi:10.1002/andp.19123430404) is an external ref: its Crossref record could not be fetched on 2026-12-15, so the checked source is the Goenner 2004 review, which covers it."),
    ("hilbert-1915", "Hilbert's 1915 foundations of physics", "One variational principle combining Einstein's gravity with Mie's electrodynamics was meant to derive all of physics; the gravity half survives as GR, the matter half failed with Mie.", "unification", "classical", None, "KILLED", "reg.einstein-uft", "Goenner 2004", REOPEN, False,
     "Primary paper (Hilbert 1915, Die Grundlagen der Physik, Nachr. Ges. Wiss. Göttingen) has no DOI; checked source is the Goenner 2004 review."),
    ("born-infeld", "Born–Infeld unitarian field theory", "Nonlinear electrodynamics with a maximal field strength makes the electron's self-energy finite, as a field theory of the electron; failed as a theory of matter (no spin, no quanta) but survives as the D-brane effective action.", "unification", "classical", None, "KILLED", "reg.born-infeld", "Born & Infeld 1934", REOPEN, False,
     "GUESS: verdict KILLED for the original aim (theory of the electron); its afterlife as the D-brane action is a reuse, not a survival of the claim."),
    ("einstein-rosen-particle", "Einstein–Rosen bridge particle model", "Particles as 'bridges' joining two sheets of a regularised Schwarzschild / Reissner–Nordström geometry, to get matter from pure field; no atomistic or quantum account followed.", "unification", "classical", None, "KILLED", "reg.einstein-rosen-particle", "Einstein & Rosen 1935", REOPEN, False,
     "The bridge geometry is reused by ER = EPR (a.prog.er-epr) for a different claim."),
    ("geometrodynamics", "Wheeler geometrodynamics", "Mass, charge and particles as pure geometry: 'mass without mass' (geons) and 'charge without charge' (field lines threading wormholes); the program did not accommodate spin-1/2 matter and was given up.", "unification", "classical", None, "KILLED", "reg.geometrodynamics", "Misner & Wheeler 1957", REOPEN, False,
     "GUESS: the stated reason (spin-1/2) is from secondary accounts and needs its own source before promotion. Its quantum version is a.prog.wheeler-dewitt."),
    ("schrodinger-affine", "Schrödinger purely affine unified field theory", "Gravity, electromagnetism and a meson field from one non-symmetric affine connection (1943–1951); loudly announced in 1947, gave no new physics, abandoned.", "unification", "classical", None, "KILLED", "reg.goenner-uft-2", "Goenner 2014", REOPEN, False, ""),
    # --- theory of everything -----------------------------------------------------------------
    ("heisenberg-spinor", "Heisenberg nonlinear spinor theory", "All particles from one nonlinear self-interacting spinor field equation with a fundamental length ('Weltformel', 1958); Pauli withdrew, no working mass spectrum, superseded by quarks and gauge theories.", "unification", "toe", None, "KILLED", "reg.heisenberg-spinor", "Dürr 1966", REOPEN, False,
     "Checked source is Dürr's 1966 review chapter; the 1959 Z. Naturforsch. paper (Dürr, Heisenberg, Mitter, Schlieder, Yamazaki) is an external ref (Crossref fetch failed 2026-12-15)."),
    ("tgd", "Topological geometrodynamics (TGD)", "Spacetime is a 4-surface in M4 × CP2; particle families from surface topology, with p-adic physics and a theory of consciousness attached; mostly self-published.", "unification", "toe", None, "NOT-TESTABLE-YET", "reg.tgd", "Pitkänen 1995", TOE, True, ""),
    ("process-physics", "Process Physics (Cahill)", "Space and quantum matter emerge from a stochastic, self-referential information network; claims absolute motion is seen in Michelson–Morley-type data.", "unification", "toe", None, "OPEN", "reg.process-physics", "Cahill 2001", TOE, True,
     "Verdict to be checked: its absolute-motion claims appear to conflict with modern Lorentz-invariance bounds (a.prog.liv-review); KILLED needs that result cited against it."),
    ("scale-relativity", "Scale relativity (Nottale)", "Relativity extended to changes of scale: spacetime is continuous but fractal (non-differentiable), from which quantum mechanics and gauge fields are claimed to follow.", "unification", "toe", None, "OPEN", "reg.scale-relativity", "Nottale 2008", TOE, False,
     "GUESS: fringe=false (published in journals but outside the mainstream). Verdict to be checked."),
    ("octonions", "Division-algebra (octonion) unification", "The SM gauge group and one generation's charges from ladder operators of the complex octonions C⊗O (Dixon, Furey, Gresnigt and others); no dynamics or masses yet.", "unification", "toe", None, "OPEN", "reg.octonions", "Furey 2018", TOE, False, ""),
    ("helon", "Bilson-Thompson helon (braid) model", "SM fermions and bosons as braids of three twisted ribbons (topological preons), later proposed as excitations of LQG spin networks.", "unification", "toe", None, "OPEN", "reg.helon", "Bilson-Thompson 2005", TOE, False,
     "GUESS: placed as a member of the TOE set; it could instead be a refinement of preons (a.prog.preons) or of LQG."),
    ("schmidhuber", "Schmidhuber computable universes", "Our universe is one output of a short program that computes all computable universes; predicts simple laws and no truly random (non-computable) quantum outcomes.", "unification", "toe", "x.attempt.discrete-computational-universe", "NOT-TESTABLE-YET", "reg.schmidhuber", "Schmidhuber 1999", TOE, False, ""),
    # --- quantum gravity ----------------------------------------------------------------------
    ("regge-calculus", "Regge calculus / quantum Regge calculus", "GR on piecewise-flat simplicial manifolds with curvature on hinges; quantised by summing over edge lengths (Hamber, Williams); ancestor of CDT and spin foams.", "quantum-gravity", "qg", None, "OPEN", "reg.regge-calculus", "Regge 1961", QG, False,
     "Checked source is the classical 1961 paper; the quantum version needs its own source."),
    ("snyder", "Snyder noncommutative spacetime", "Spacetime coordinates as non-commuting operators with a minimal length that keeps Lorentz invariance (1947); ancestor of NCG, DSR and kappa-Minkowski.", "quantum-gravity", "qg", None, "OPEN", "reg.snyder", "Snyder 1947", QG, False, ""),
    ("wheeler-dewitt", "Canonical quantum geometrodynamics (Wheeler–DeWitt)", "Quantise GR's constraints in metric variables, giving the timeless equation HΨ = 0; ill-defined beyond minisuperspace and largely superseded by connection variables (LQG).", "quantum-gravity", "qg", None, "NOT-TESTABLE-YET", "reg.wheeler-dewitt", "DeWitt 1967", QG, False,
     "Its problem of time is a.prog.problem-of-time."),
    ("perturbative-qg", "Perturbative quantum GR", "Quantise GR as a spin-2 field on flat space (Feynman, DeWitt); the two-loop divergence shows it is non-renormalisable, so not a UV completion, though it survives as a low-energy effective theory.", "quantum-gravity", "qg", None, "KILLED", "reg.perturbative-qg", "Goroff & Sagnotti 1986", REOPEN, False,
     "KILLED as a UV completion only; as an effective field theory below the Planck scale it is standard."),
    ("higher-spin", "Vasiliev higher-spin gravity", "Gravity inside a consistent interacting theory of infinitely many massless higher-spin gauge fields on (A)dS; conjectured tensionless limit of string theory.", "quantum-gravity", "qg", None, "OPEN", "reg.higher-spin", "Vasiliev 1990", QG, False, ""),
    ("heterotic", "Heterotic string", "Closed string with a 26D bosonic left-moving and a 10D superstring right-moving sector, giving E8×E8 or SO(32); Calabi–Yau compactifications gave the first semi-realistic string particle physics.", "quantum-gravity", "qg", "x.attempt.string-theory", "OPEN", "reg.heterotic", "Gross et al. 1985", QG, False, ""),
    ("ikkt", "IKKT matrix model", "Non-perturbative definition of type IIB superstrings as a 10D zero-dimensional matrix model; spacetime emerges from the matrices' eigenvalues.", "quantum-gravity", "qg", "x.attempt.string-theory", "OPEN", "reg.ikkt", "Ishibashi et al. 1996", QG, False, ""),
    # --- emergent gravity ---------------------------------------------------------------------
    ("tensor-network-spacetime", "Tensor-network spacetime (MERA holography)", "Bulk geometry is the network of entanglement renormalisation (MERA) or a holographic code for a boundary state; Ryu–Takayanagi entropy as minimal cuts.", "quantum-gravity", "emerge", "x.attempt.entanglement-spacetime", "OPEN", "reg.tensor-network-spacetime", "Swingle 2009", QG, False, ""),
    # --- quantum measurement ------------------------------------------------------------------
    ("invariant-set", "Invariant set theory (Palmer)", "States of the world lie on a fractal invariant set in state space; counterfactual settings off the set are undefined, giving a superdeterministic reading of Bell tests.", "quantum-foundations", "qm", "x.attempt.superdeterminism", "OPEN", "reg.invariant-set", "Palmer 2008", QM, False, ""),
    ("trace-dynamics", "Adler trace dynamics", "Quantum theory as the statistical thermodynamics of an underlying classical matrix dynamics; fluctuations around equilibrium drive state-vector reduction.", "quantum-foundations", "qm", None, "OPEN", "reg.trace-dynamics", "Adler 2002", QM, False, ""),
    ("many-interacting-worlds", "Many interacting worlds", "A large finite set of classical worlds with a repulsive inter-world force reproduces quantum effects, deviating from QM when the number of worlds is finite.", "quantum-foundations", "qm", None, "OPEN", "reg.many-interacting-worlds", "Hall, Deckert & Wiseman 2014", QM, False, ""),
    ("sed", "Stochastic electrodynamics", "Classical electrodynamics plus a real Lorentz-invariant zero-point radiation field explains quantum phenomena; works for the oscillator and Casimir/van der Waals forces, struggles with nonlinear systems such as hydrogen.", "quantum-foundations", "qm", None, "OPEN", "reg.sed", "Boyer 1975", QM, False,
     "Verdict to be checked: simulations reporting hydrogen self-ionisation would make it KILLED, but that result needs its own source entry."),
    # --- gauge unification --------------------------------------------------------------------
    ("trinification", "Trinification SU(3)^3", "Quarks, antiquarks and leptons fill a 27 of SU(3)_C×SU(3)_L×SU(3)_R with a cyclic Z3; no gauge-boson-mediated proton decay at tree level; an E6 subgroup.", "unification", "gut", None, "OPEN", "reg.trinification", "Willenbrock 2003", GUT, False,
     "Original proposal (de Rújula, Georgi & Glashow 1984, workshop proceedings) is an external ref without a checked identifier."),
    ("e6-gut", "E6 grand unification", "One generation in the 27 of E6, with extra exotic fermions; arises naturally in heterotic-string compactifications.", "unification", "gut", None, "OPEN", "reg.e6-gut", "Gürsey, Ramond & Sikivie 1976", GUT, False, ""),
]

VERDICT_TEXT = {
    "KILLED": "KILLED in the literature (kept in the set, shown as killed; reason in b.pattern).",
    "OPEN": "Open: no decisive test yet.",
    "NOT-TESTABLE-YET": "Not testable yet.",
}


def q(s: str) -> str:
    """YAML double-quoted scalar."""
    return json.dumps(s, ensure_ascii=False)


def set_tail(base: str) -> str:
    """Relation / catch-all sentences copied verbatim from the set's other-card member text."""
    member = (XL / f"physics__physics__attempt-{base}-question.yaml").read_text()
    m = re.search(r"Rival relation: .*?(?= Deciding observation:|\"$)", member, re.M | re.S)
    return m.group(0).strip()


def write_program(e) -> None:
    slug, title, stmt, area, setk, refines, verdict, src, by, changes, fringe, note = e
    base = SETS[setk][1]
    ident = next((s[3] for s in NEW_SOURCES if s[0] == src), None)
    if ident is None:
        ident = next(x["identifier"] for x in json.loads(SRC.read_text()) if x["id"] == src)
    related = [f"x.attempt.{base}-question", f"x.attempt.{slug}"]
    if refines:
        related.insert(1, refines)
    lines = [
        f"id: a.prog.{slug}", "kind: program", f"title: {q(title)}", f"statement: {q(stmt)}",
        "field: physics", f"area: {area}", "origin:",
        f"  type: {'fringe-proposal' if fringe else 'outside-program'}",
    ]
    if not fringe:
        lines.append(f"  by: {q(by)}")
    lines += [f"  ref: {q(ident)}", "label: CONJECTURE", "status: active", f"verdict: {verdict}"]
    if fringe:
        lines.append("fringe: true")
    lines += ["related:"] + [f"- {r}" for r in related]
    lines += ["sources:", f"- {src}", f"changes_if: {q(changes)}", f"proposed_by: {q(PROPOSER)}"]
    notes = (f"Intake from the systematic sweep of {DATE} (Wikipedia TOE / quantum gravity / classical UFT lists, "
             f"Goenner's Living Reviews histories). Verdict is the state in the literature, not a locked atlas test. "
             f"Checked source = {by} ({ident}).")
    if fringe:
        notes += " Fringe: not peer-reviewed or rejected by mainstream review; listed so the atlas is complete."
    if note:
        notes += " " + note
    lines.append(f"notes: {q(notes)}")
    (PROG / f"{slug}.yaml").write_text("\n".join(lines) + "\n")


def write_card(e, members: list[str]) -> None:
    slug, title, stmt, area, setk, refines, verdict, src, by, changes, fringe, note = e
    rival_set, base = SETS[setk]
    qid = f"x.attempt.{base}-question"
    qstmt = re.search(r"^statement: (.*)$", (ROOT / f"atlas/questions/{rival_set}.yaml").read_text(), re.M).group(1).strip("'\"")
    breaks = f"Breaks, or loses its share in a combinable set, if the deciding observation for this question goes against it: {changes}"
    if refines:
        conn = (f"Refinement of {refines}, related to {qid}. {stmt} {VERDICT_TEXT[verdict]} It is kept as a crosslink, "
                f"related to {refines} and to {qid}, and is not a member of the rival set. "
                f"The attempt entry a.prog.{slug} holds the checked source and the literature verdict.")
    else:
        conn = f"Rival answer to {qid}. {stmt} {VERDICT_TEXT[verdict]} {set_tail(base)} The attempt entry a.prog.{slug} holds the checked source and the literature verdict."
    cnotes = f"Rival card from the systematic sweep of {DATE} (Claude, first draft; field owner to check). Literature verdict: {verdict}."
    if fringe:
        cnotes += " Fringe proposal (not peer-reviewed or rejected by mainstream review); listed so the atlas is complete."
    lines = [
        f"id: x.attempt.{slug}", "a:", "  field: physics",
        f"  pattern: {q(f'Open question {qid}: {qstmt}')}", "  refs:", f"  - {qid}",
        "b:", "  field: physics", f"  pattern: {q(f'Rival: {title}. {stmt}')}", "  refs:", f"  - a.prog.{slug}",
        f"connection: {q(conn)}", "label: CONJECTURE", "support: mechanism", "claim: cause",
        f"breaks_if: {q(breaks)}", "sources:", f"- {src}",
        f"status: {'active' if refines else 'contested'}", "proposed_by: claude", f"notes: {q(cnotes)}",
    ]
    if refines:
        lines += ["related:", f"- {refines}", f"- {qid}"]
    else:
        rel = re.search(r"^relation: (\w+)", (XL / f"physics__physics__attempt-{base}-question.yaml").read_text(), re.M).group(1)
        lines += [f"relation: {rel}", f"rival_set: {rival_set}", "rival_role: rival", "rivals:"] + [f"- {m}" for m in members]
    (XL / f"physics__physics__attempt-{slug}.yaml").write_text("\n".join(lines) + "\n")


def add_members(base: str, new_ids: list[str]) -> list[str]:
    """Insert new ids before the '-other' entry in every member's rivals (and the question's a.refs)."""
    rival_set = next(s for s, b in SETS.values() if b == base)
    other = f"x.attempt.{base}-other"
    files = [p for p in XL.glob("*.yaml") if re.search(rf"^rival_set: {re.escape(rival_set)}$", p.read_text(), re.M)]
    members = None
    for p in files:
        text = p.read_text()
        out = []
        for line in text.splitlines(keepends=True):
            m = re.match(rf"^(\s*)- {re.escape(other)}\s*$", line)
            if m:
                block = []  # the contiguous list this '-other' line closes
                for prev in reversed(out):
                    if not re.match(r"^\s*- ", prev):
                        break
                    block.append(prev.strip())
                for nid in new_ids:
                    if f"- {nid}" not in block:
                        out.append(f"{m.group(1)}- {nid}\n")
            out.append(line)
        new = "".join(out)
        if p.name.endswith(f"{base}-question.yaml"):
            def extend(mt):
                listed = mt.group(1)
                add = [n for n in new_ids if n not in listed]
                return f"Named rivals are sibling cards: {listed}{''.join(', ' + n for n in add)}."
            new = re.sub(r"Named rivals are sibling cards: ([^.]*(?:\.[a-z][^.]*)*)\.", extend, new, count=1)
        p.write_text(new)
        if members is None or p.name.endswith(f"{base}-other.yaml"):
            members = re.findall(r"^- (x\.\S+)$", new.split("\nrivals:\n", 1)[1], re.M)
    return members or []


def update_sources() -> None:
    data = json.loads(SRC.read_text())
    have = {x["id"] for x in data}
    for sid, title, year, ident, authors in NEW_SOURCES:
        if sid not in have:
            data.append({"id": sid, "title": title, "year": year, "identifier": ident, "verified": True, "authors": authors})
    SRC.write_text(json.dumps(data, indent=1, ensure_ascii=False) + "\n")


def update_docs() -> None:
    srcs = {x["id"]: x for x in json.loads(SRC.read_text())}
    rows = list(csv.reader(io.StringIO(CSV.read_text())))
    header, body = rows[0], rows[1:]
    group_of = {r[14]: r[3] for r in body}
    have = {r[14] for r in body}
    md_rows, rd_rows = [], []
    for e in INTAKE:
        slug, title, stmt, area, setk, refines, verdict, src, by, changes, fringe, note = e
        pid = f"a.prog.{slug}"
        if pid in have:
            continue
        rival_set, base = SETS[setk]
        sib = next((r for r in body if r[17].startswith(("exclusive", "combinable")) and f"({rival_set};" in r[17]), None)
        group = sib[3] if sib else setk
        rel = re.search(r"^relation: (\w+)", (XL / f"physics__physics__attempt-{base}-question.yaml").read_text(), re.M).group(1)
        rr = f"related to {refines}" if refines else f"{rel} ({rival_set}; member x.attempt.{slug})"
        s = srcs[src]
        row = [title, "physics", area, group, stmt, "CONJECTURE", "active", verdict, "yes" if fringe else "", s["identifier"],
               s["title"], "", "NO", "", pid, "", "related" if refines else "rival", rr]
        body.append(row)
        f = " *(fringe)*" if fringe else ""
        md_rows.append(f"| {title}{f} | physics/{area} | {stmt} | CONJECTURE | {verdict} | {s['identifier']} |  | NO | {pid} |  | {row[16]} | {rr} |")
        rd_rows.append(f"| {pid} | {title} | CONJECTURE | active | {verdict} |")
    buf = io.StringIO()
    csv.writer(buf, lineterminator="\r\n" if "\r\n" in CSV.read_text(newline="") else "\n").writerows([header] + body)
    CSV.write_text(buf.getvalue())

    md = REG_MD.read_text()
    if md_rows:
        md = md.rstrip("\n") + "\n" + "\n".join(md_rows) + "\n"
    n = len(body)
    md = re.sub(r"Rows: \*\*\d+\*\*", f"Rows: **{n}**", md, count=1)
    note = f"- Intake {DATE}: rows added from a systematic sweep (classical UFT history, TOE and quantum-gravity lists) by tools/intake_programs.py, appended at the end of the table (no citation counts)."
    if note not in md:
        md = md.replace("\n## Surveys used", f"\n{note}\n\n## Surveys used", 1)
    verd = Counter(r[7] for r in body)
    lab = Counter(r[5] for r in body)
    vt = "| verdict | n |\n|---|---|\n" + "".join(f"| {k} | {v} |\n" for k, v in verd.most_common())
    lt = "| label | n |\n|---|---|\n" + "".join(f"| {k} | {v} |\n" for k, v in lab.most_common())
    md = re.sub(r"\| verdict \| n \|\n\|---\|---\|\n(?:\|.*\|\n)+", vt, md, count=1)
    md = re.sub(r"\| label \| n \|\n\|---\|---\|\n(?:\|.*\|\n)+", lt, md, count=1)
    md = re.sub(r"Fringe rows: \d+\.", f"Fringe rows: {sum(1 for r in body if r[8] == 'yes')}.", md, count=1)
    REG_MD.write_text(md)

    rd = README.read_text()
    head, _, rest = rd.partition("## programs (")
    table = rest.split("\n")
    existing = [l for l in table if l.startswith("| a.prog.")]
    allrows = sorted(set(existing) | set(rd_rows), key=lambda l: l.split(" | ")[0])
    start = table.index(existing[0])
    end = start + len(existing)
    table[start:end] = allrows
    table[0] = f"{len(allrows)})"
    README.write_text(head + "## programs (" + "\n".join(table))


def main() -> None:
    update_sources()
    by_set: dict[str, list] = {}
    for e in INTAKE:
        if not (PROG / f"{e[0]}.yaml").exists():
            write_program(e)
        if e[5] is None:
            by_set.setdefault(SETS[e[4]][1], []).append(e)
    for base, es in by_set.items():
        members = add_members(base, [f"x.attempt.{e[0]}" for e in es])
        for e in es:
            write_card(e, members)
    for e in INTAKE:
        if e[5] is not None:
            write_card(e, [])
    update_docs()


if __name__ == "__main__":
    main()
