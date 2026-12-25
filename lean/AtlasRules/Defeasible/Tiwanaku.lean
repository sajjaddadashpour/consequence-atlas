import AtlasRules.Defeasible

/-!
# First rival set: why Tiwanaku collapsed (q.hist.tiwanaku-collapse-causes)

Step 4 starts with one history question. Was a prolonged drought the primary cause of the
collapse of the Tiwanaku state around A.D. 1100? The set is exclusive: yes (Binford et al. 1997),
no drought of the needed scale before the collapse (Calaway 2005; Bruno et al. 2021), and the
"other" branch (not primary, or it differs by place; Erickson 1999). `tiwanaku` copies the set from
the atlas, each rival's `breaks_if` word for word; the Lean workflow checks the copy against the
records (verify/tests/test_lean_rules.py), including `killed`, the rivals whose test the atlas
records as met (none here).

What Lean then shows follows from the general theorems in `Defeasible.lean`:

* `today`: with no test met, as the atlas records it, every member is open: nothing stands and
  nothing is beaten. That is the `contested` status the cards carry, now derived.
* `if_redated`: if the no-drought reading's test were met (Bruno et al.'s drought re-dated to at or
  before the collapse), that reading would be beaten, and the drought reading still would not
  stand: the other branch blocks a win by elimination.
-/

namespace Atlas.Defeasible.Tiwanaku

def tiwanaku : RivalSet where
  question := "q.hist.tiwanaku-collapse-causes"
  relation := .exclusive
  other := "x.hist.tiwanaku-collapse-causes-other"
  rivals := ["x.hist.tiwanaku-drought", "x.hist.tiwanaku-no-drought-signal"]
  killed := []
  breaksIf := [
    ("x.hist.tiwanaku-drought",
     "Independent dated lake-level and field-use records show that Tiwanaku raised fields and production continued through the drier period, or that collapse preceded it; or the ice-core and lake dating are shown not to match the 12th-century disintegration."),
    ("x.hist.tiwanaku-no-drought-signal",
     "Dated, independent lake-level and settlement records show a drought of the needed scale at or before the collapse c. A.D. 1100; or Bruno et al.'s prolonged drought beginning c. 1200 is re-dated to at or before the collapse at that scale.")]

theorem wellFormed : tiwanaku.WellFormed := by unfold RivalSet.WellFormed; decide

/-- Today every member is open: nothing stands and nothing is beaten. -/
theorem today : ∀ m ∈ tiwanaku.members,
    ¬ (tiwanaku.af tiwanaku.recorded).In (.member m) ∧ ¬ (tiwanaku.af tiwanaku.recorded).Beaten (.member m) := by
  intro m hm
  refine ⟨exclusive_nothing_stands _ _ rfl wellFormed hm, ?_⟩
  rcases List.mem_cons.1 hm with rfl | hr
  · rintro ⟨c, hc, hco⟩
    cases c with
    | test t => exact absurd (hco.2.1 ▸ hco.2.2) wellFormed
    | member a => exact exclusive_nothing_stands _ _ rfl wellFormed hco.1 hc
  · exact (exclusive_unmet_open _ _ rfl wellFormed hr (by unfold RivalSet.recorded; simp [tiwanaku])).2

/-- The no-drought reading's test is met. -/
def redated : String → Prop := (· = "x.hist.tiwanaku-no-drought-signal")

theorem if_redated :
    (tiwanaku.af redated).Beaten (.member "x.hist.tiwanaku-no-drought-signal") ∧
    ¬ (tiwanaku.af redated).In (.member "x.hist.tiwanaku-drought") ∧
    ¬ (tiwanaku.af redated).Beaten (.member "x.hist.tiwanaku-drought") ∧
    ¬ (tiwanaku.af redated).In (.member tiwanaku.other) :=
  ⟨met_beaten _ _ rfl (by decide),
   (exclusive_unmet_open _ _ rfl wellFormed (by decide) (by unfold redated; decide)).1,
   (exclusive_unmet_open _ _ rfl wellFormed (by decide) (by unfold redated; decide)).2,
   other_never_stands _ _ wellFormed⟩

end Atlas.Defeasible.Tiwanaku
