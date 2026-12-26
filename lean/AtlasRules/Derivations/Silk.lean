import AtlasRules.Statements.Silk
import AtlasRules.Derivations.Common
import AtlasRules.Cites

/-!
# The Silk-damping limit in dial units

Claim (link l.s07g.baryon-silk): the published cut "baryon fraction below about 1/2" becomes
x < 5.36 on the baryon-asymmetry dial, x = 1 being ours.

**Imported:** the cut (Tegmark, Aguirre, Rees & Wilczek 2006, Table 4) and today's densities
(Planck 2018). **Assumed:** baryons scale with the dial while dark matter per photon stays at ours.
**Checked:** the conversion, both ways: x passes the cut exactly when x < 0.120 / 0.0224 = 5.357…
-/

namespace Atlas.Derivations.Silk

theorem dial_cited (ok : Rat → Prop) (Ωb Ωc : Rat)
    (hcut : Atlas.Cites "tarw2006" (∀ f, ok f ↔ f < 1 / 2))
    (hΩ : Atlas.Cites "planck2018" (Ωb = 0.0224 ∧ Ωc = 0.120)) :
    ∃ L : Rat, (5.35 < L ∧ L < 5.36) ∧
      ∀ x : Rat, 0 < x → (ok (x * Ωb / (x * Ωb + Ωc)) ↔ x < L) := by
  obtain ⟨hb, hc⟩ := hΩ.holds
  subst hb hc
  refine ⟨0.120 / 0.0224, by decide +kernel, fun x hx => ?_⟩
  rw [hcut.holds]
  have hd : 0 < x * 0.0224 + 0.120 := by grind
  rw [Rat.div_lt_iff hd]
  constructor <;> intro h <;> grind

end Atlas.Derivations.Silk
