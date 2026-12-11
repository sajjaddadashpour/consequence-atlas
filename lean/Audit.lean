import AtlasRules
/-! Prints the axioms each headline theorem rests on. `verify/tests/test_lean_rules.py` requires
nothing beyond Lean's three standard axioms (propext, Classical.choice, Quot.sound): no gaps,
no compiler-trusted decisions, no new axiom. Run: `lake env lean Audit.lean`. -/
open Atlas Atlas.Derivations
#print axioms Atlas.Graph.weakest_link
#print axioms Atlas.Graph.no_cycle
#print axioms Atlas.Check.sound
#print axioms Atlas.Check.no_cycle_of_cert
#print axioms Atlas.answered_needs_established
#print axioms Atlas.unbacked_irrelevant
#print axioms Atlas.cap_off_axis_le_conjecture
#print axioms D1.n3_stable
#print axioms D1.n4_no_extremum
#print axioms D1.n5_only_maximum
#print axioms D1.n5_maximum_is_maximum
#print axioms D1.n2_stable
#print axioms D1.n1_stable
#print axioms D2.n3_eigenfunction
#print axioms D2.n3_bounded
#print axioms D2.n5_collapse
#print axioms D3.size_scaling
#print axioms D3.rydberg_scaling
#print axioms D3.speed
#print axioms D3.row_0_02
#print axioms D5.z_dirac
#print axioms D5.z_cr
#print axioms D5.fission_test_exact
#print axioms D5.z_fis_ours
#print axioms D6.barnes
#print axioms D6.tegmark
#print axioms D6.adams
#print axioms D6.coulomb
#print axioms D7.landauer_300K
#print axioms D9.stable_iff
#print axioms D9.central
#print axioms D9.band_low
#print axioms D9.band_high
#print axioms D10.bound_411
#print axioms D10.dial_189
#print axioms D10.old_57_5
#print axioms D11.invH0_14_51
#print axioms D11.invHL_17_53
#print axioms D11.benchmarks
