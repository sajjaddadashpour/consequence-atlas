"""Chain pointers (explains) for the 73 programs that had none, pass 6 (2026-12-16). Run: python3 tools/explains_pass6.py . (refuses to overwrite existing pointers)."""
import sys, yaml
from pathlib import Path
ROOT = Path(sys.argv[1])
OUT = "Asks how a measurement ends in one definite result, the question this step names."
BH = "Is about black holes and what happens to what falls into them, the subject of this step."
G = "guess"; R = "in-record"
P = {}
for s in ["consistent-histories","csl","copenhagen","spekkens-toy","many-worlds","grw","invariant-set","many-interacting-worlds","montevideo","nelson-stochastic","qbism","relational-qm","retrocausality","ensemble","superdeterminism","thermal-interpretation","transactional","bohmian"]:
    P[s] = [("s01b.outcomes", OUT, R)]
P["trace-dynamics"] = [("s01b.outcomes", "Explains the reduction of the quantum state to one outcome by fluctuations of an underlying matrix dynamics.", R)]
P["diosi-penrose"] = [("s01b.outcomes", "Proposed gravity-driven collapse as the way one outcome is picked; its parameter-free form is ruled out.", R)]
P["local-hv"] = [("s01b.outcomes", "Tried to explain outcomes by local hidden values fixed in advance; Bell tests rule this out.", R)]
P["noncontextual-hv"] = [("s01b.outcomes", "Tried to explain outcomes by hidden values independent of how they are measured; contextuality tests rule this out.", R)]
P["local-friendliness"] = [("s01b.outcomes", "A no-go result about observers' outcomes (Wigner's friend): it limits which accounts of definite outcomes can hold.", R)]
P["qm-reconstruction"] = [("s01.predictable-laws", "Derives the rules of quantum theory from a few physical principles, so the laws themselves would follow from those principles.", G)]
P["real-qm"] = [("s01.predictable-laws", "Asked whether the quantum laws could use real numbers only; experiments rule that out, so the laws need complex numbers.", R)]
P["it-from-bit"] = [("s01b.outcomes", "Makes yes/no observations the root of physical reality, so definite outcomes would come first and the world after.", R)]
for s in ["firewall","remnants","complementarity","bh-final-state","er-epr","fuzzball","gravastar","hawking-loss","islands","nonviolent-nonlocality","page-curve","planck-stars","soft-hair"]:
    P[s] = [("s07b.black-holes", BH, R)]
P["area-quantization"] = [("s07b.black-holes", "Says the area of a black hole's horizon comes in discrete steps.", R)]
P["strominger-vafa"] = [("s07b.black-holes", "Counts the microscopic states of certain black holes in string theory and recovers their entropy.", R)]
P["bh-superradiance"] = [("s07b.black-holes", "Uses spinning black holes as detectors: light bosons would drain their spin.", R)]
P["hawking-page-weak-coupling-2026"] = [("s07b.black-holes", "Studies when black holes form in a box of hot quantum matter (the Hawking-Page transition).", G)]
P["hubble-tension"] = [("hubble-rate", "Is the disagreement between early-universe and local measurements of this dial.", R)]
P["early-de"] = [("hubble-rate", "Adds a brief burst of dark energy before the cosmic background formed, to raise the inferred value of this dial.", R)]
P["tired-light"] = [("hubble-rate", "Tried to explain redshift without expansion, so there would be no expansion rate; supernova time dilation rules it out.", R)]
P["steady-state"] = [("hubble-rate", "Kept the expansion rate fixed for ever, with matter created to keep the density constant; the cosmic background rules it out.", G)]
P["qssc"] = [("hubble-rate", "An expanding universe that oscillates around a steady state, with creation events; the expansion rate is its central quantity.", G)]
for s, how in [("dsr", "Adds a second invariant scale to relativity, so the speed of high-energy light signals might depend on energy."),
               ("rainbow-gravity", "Lets the geometry felt by a signal depend on its energy, which could change how light travels."),
               ("liv", "Proposed that the speed of light depends on energy at the Planck scale; gamma-ray timing rules out the linear form."),
               ("sme", "A framework for every possible small breaking of the symmetry behind a fixed signal speed, used to set limits."),
               ("liv-review", "Surveys the tests of whether signals keep one fixed speed limit at all energies.")]:
    P[s] = [("s02.sharp-signals", how, G)]
P["opera-ftl"] = [("s02.sharp-signals", "Claimed neutrinos beat the speed of light; a faulty cable explained it, and the speed limit stands.", R)]
for s, how in [("muon-g2", "A measured magnetic strength of the muon that once disagreed with theory, which new forces or particles could have explained."),
               ("b-anomalies", "Decay ratios that hinted at new forces between quarks and leptons; later data fit the Standard Model."),
               ("x17", "A claimed new light particle, which would be a new force in the bottom rules."),
               ("zprime", "A new heavy force carrier, which would add a force to the bottom rules."),
               ("leptoquarks", "New particles linking quarks and leptons, which would change the bottom rules."),
               ("fourth-generation", "A fourth copy of the matter particles; Higgs production rates rule it out."),
               ("monopoles", "Particles with a single magnetic pole, which grand unified rules predict; none has been found.")]:
    P[s] = [("s00.rules", how, G)]
P["cdf-w"] = [("weak-scale", "A measured W mass above the Standard Model value, which would shift the physics of the weak scale.", R)]
P["proton-radius"] = [("s04.stable-atoms", "A disagreement over the size of the proton, measured with hydrogen atoms; newer measurements agree.", R)]
P["missing-baryons"] = [("s07g.galaxies", "Where the ordinary matter between galaxies is; it was found in the gas between them.", G)]
P["antimatter-gravity"] = [("s03.orbits-atoms-gravity", "Tests that antimatter falls under gravity like matter; it does.", R)]
P["flyby"] = [("s03.orbits-atoms-gravity", "Small unexplained speed changes of spacecraft flying past Earth, a possible gap in our account of gravity.", G)]
P["pioneer"] = [("s03.orbits-atoms-gravity", "An unexplained pull on the Pioneer spacecraft; heat from the craft explains it.", R)]
P["clifton-review"] = [("s03.orbits-atoms-gravity", "Surveys the alternatives to Einstein's account of gravity.", R)]
P["cold-fusion"] = [("s08.fusion-hoyle", "Claimed fusion at room temperature; it was never reliably repeated, and fusion still needs the heat of stars.", G)]
for s, how in [("amplituhedron", "Rebuilds particle scattering from geometry, with locality and unitarity coming out instead of going in."),
               ("twistor-string", "A string theory in twistor space that reproduces gauge-theory scattering, with gravity as a possible completion."),
               ("weak-gravity-conjecture", "Says any consistent quantum gravity makes gravity the weakest force."),
               ("modular-bootstrap-spinless-2026", "A bound from consistency of two-dimensional theories that bears on which quantum-gravity theories can exist.")]:
    P[s] = [("s03.orbits-atoms-gravity", how, G)]
W = "Claude (first draft, 2026-12-16; field owner to check)"
n = 0
for slug, ex in P.items():
    f = ROOT / "atlas/attempts/programs" / f"{slug}.yaml"
    d = yaml.safe_load(f.read_text())
    assert not d.get("explains"), slug
    lines = ["explains:"]
    for t, how, b in ex:
        lines += [f"- target: {t}", f"  how: {yaml.safe_dump(how, width=10**6, allow_unicode=True).strip().removesuffix('...').strip()}", f"  basis: {b}"]
        n += 1
    txt = f.read_text()
    if not txt.endswith("\n"): txt += "\n"
    f.write_text(txt + "\n".join(lines) + "\n")
print(n, "pointers on", len(P), "programs;", sum(1 for e in P.values() for x in e if x[2] == G), "guesses")
