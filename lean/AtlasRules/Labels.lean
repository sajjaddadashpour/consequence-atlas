/-!
# Atlas labels

The label vocabularies of `schema/label.schema.json`, and `dependency_cap` from
`verify/validate.py`: how the label of a `depends_on` target limits the claim resting on it.
-/

namespace Atlas

/-- Strength axis shared by crosslinks and attempts, weakest first
(`STRENGTH` in `verify/validate.py`). -/
inductive Strength where
  | analogyOnly
  | conjecture
  | mainstream
  | established
  deriving DecidableEq, Repr, Inhabited

namespace Strength

def rank : Strength → Nat
  | analogyOnly => 0
  | conjecture => 1
  | mainstream => 2
  | established => 3

def ofString? : String → Option Strength
  | "ANALOGY-ONLY" => some analogyOnly
  | "CONJECTURE" => some conjecture
  | "MAINSTREAM-HYPOTHESIS" => some mainstream
  | "ESTABLISHED" => some established
  | _ => none

def toString : Strength → String
  | analogyOnly => "ANALOGY-ONLY"
  | conjecture => "CONJECTURE"
  | mainstream => "MAINSTREAM-HYPOTHESIS"
  | established => "ESTABLISHED"

instance : ToString Strength := ⟨toString⟩

/-- `a ≤ b`: `a` is no stronger than `b`. -/
instance : LE Strength := ⟨fun a b => a.rank ≤ b.rank⟩
instance (a b : Strength) : Decidable (a ≤ b) := inferInstanceAs (Decidable (a.rank ≤ b.rank))

theorem rank_injective {a b : Strength} (h : a.rank = b.rank) : a = b := by
  cases a <;> cases b <;> simp_all [rank]

theorem le_refl (a : Strength) : a ≤ a := Nat.le_refl a.rank
theorem le_trans {a b c : Strength} (h₁ : a ≤ b) (h₂ : b ≤ c) : a ≤ c := Nat.le_trans h₁ h₂
theorem le_antisymm {a b : Strength} (h₁ : a ≤ b) (h₂ : b ≤ a) : a = b :=
  rank_injective (Nat.le_antisymm h₁ h₂)
theorem le_total (a b : Strength) : a ≤ b ∨ b ≤ a := Nat.le_total a.rank b.rank

/-- Every label string the schema allows round-trips. -/
theorem ofString_toString (s : Strength) : ofString? s.toString = some s := by
  cases s <;> rfl

end Strength

/-- Experiment-card labels (`cardLabel`). -/
inductive CardLabel where
  | conjecture | reproduced | differs | robust | knownMechanism | novelCandidate
  | failed | deadEnd | inert
  deriving DecidableEq, Repr

def CardLabel.ofString? : String → Option CardLabel
  | "CONJECTURE" => some .conjecture
  | "REPRODUCED" => some .reproduced
  | "DIFFERS" => some .differs
  | "ROBUST" => some .robust
  | "KNOWN-MECHANISM" => some .knownMechanism
  | "NOVEL-CANDIDATE" => some .novelCandidate
  | "FAILED" => some .failed
  | "DEAD-END" => some .deadEnd
  | "INERT-BY-CONSTRUCTION" => some .inert
  | _ => none

/-- Atlas stage-to-stage link labels (`atlasLabel`, a provenance axis). -/
inductive LinkLabel where
  | derived | derivedUnderAssumption | imported | assumed | conjecture | contested
  deriving DecidableEq, Repr

def LinkLabel.ofString? : String → Option LinkLabel
  | "DERIVED" => some .derived
  | "DERIVED-UNDER-ASSUMPTION" => some .derivedUnderAssumption
  | "IMPORTED" => some .imported
  | "ASSUMED" => some .assumed
  | "CONJECTURE" => some .conjecture
  | "CONTESTED" => some .contested
  | _ => none

/-- Record kinds, as `verify/validate.py` names them. -/
inductive Kind where
  | crosslink | attempt | link | card | question | other
  deriving DecidableEq, Repr, Inhabited

def Kind.ofString : String → Kind
  | "crosslink" => .crosslink
  | "attempt" => .attempt
  | "link" => .link
  | "card" => .card
  | "question" => .question
  | _ => .other

/-- What a `depends_on` target does to the claim resting on it. -/
inductive Cap where
  /-- the dependent may be no stronger than this -/
  | rank (s : Strength)
  /-- a failed, dead-end or inert experiment card: reported, not capped -/
  | dead
  /-- another axis whose label says nothing about strength (the counted escape hatch) -/
  | none
  deriving DecidableEq, Repr

/-- `dependency_cap` in `verify/validate.py`. -/
def linkCap : LinkLabel → Cap
  | .conjecture | .derivedUnderAssumption | .contested | .assumed => .rank .conjecture
  | .derived | .imported => .none

def cardCap : CardLabel → Cap
  | .conjecture => .rank .conjecture
  | .failed | .deadEnd | .inert => .dead
  | _ => .none

def dependencyCap (kind : Kind) (label : Option String) : Cap :=
  match kind, label with
  | .crosslink, some l | .attempt, some l =>
      match Strength.ofString? l with
      | some s => .rank s
      | Option.none => .none
  | .link, some l => (LinkLabel.ofString? l).elim .none linkCap
  | .card, some l => (CardLabel.ofString? l).elim .none cardCap
  | _, _ => .none

/-- A target never lets a dependent be stronger than CONJECTURE unless it is itself a crosslink or
attempt on the strength axis. -/
theorem cap_off_axis_le_conjecture (k : Kind) (l : Option String) (s : Strength)
    (hk : k ≠ .crosslink ∧ k ≠ .attempt) (h : dependencyCap k l = .rank s) : s = .conjecture := by
  rcases hk with ⟨h1, h2⟩
  cases k <;> cases l <;> simp_all [dependencyCap]
  case link l =>
    cases hl : LinkLabel.ofString? l <;> simp_all [Option.elim]
    case some ll => cases ll <;> simp_all [linkCap]
  case card l =>
    cases hl : CardLabel.ofString? l <;> simp_all [Option.elim]
    case some cl => cases cl <;> simp_all [cardCap]

/-! ## The label table, pinned by the build

`rank` only needs to be injective for the order lemmas above, so these facts pin the actual order and
every row of the cap table to the label strings of `schema/label.schema.json` and to `STRENGTH`,
`LINK_CAP`, `CARD_CAP` and `CARD_DEAD` in `verify/validate.py`. Re-ordering a rank or changing a cap
now fails `lake build`, not only the Python comparison. -/

/-- The strength axis, weakest first: ANALOGY-ONLY < CONJECTURE < MAINSTREAM-HYPOTHESIS < ESTABLISHED. -/
theorem strength_order :
    (Strength.ofString? "ANALOGY-ONLY").map Strength.rank = some 0 ∧
    (Strength.ofString? "CONJECTURE").map Strength.rank = some 1 ∧
    (Strength.ofString? "MAINSTREAM-HYPOTHESIS").map Strength.rank = some 2 ∧
    (Strength.ofString? "ESTABLISHED").map Strength.rank = some 3 := by
  decide

/-- Every row of `dependency_cap` for links and cards, by label string. -/
theorem cap_table :
    dependencyCap .link (some "CONJECTURE") = .rank .conjecture ∧
    dependencyCap .link (some "DERIVED-UNDER-ASSUMPTION") = .rank .conjecture ∧
    dependencyCap .link (some "CONTESTED") = .rank .conjecture ∧
    dependencyCap .link (some "ASSUMED") = .rank .conjecture ∧
    dependencyCap .link (some "DERIVED") = .none ∧
    dependencyCap .link (some "IMPORTED") = .none ∧
    dependencyCap .card (some "CONJECTURE") = .rank .conjecture ∧
    dependencyCap .card (some "FAILED") = .dead ∧
    dependencyCap .card (some "DEAD-END") = .dead ∧
    dependencyCap .card (some "INERT-BY-CONSTRUCTION") = .dead ∧
    dependencyCap .card (some "REPRODUCED") = .none ∧
    dependencyCap .card (some "DIFFERS") = .none ∧
    dependencyCap .card (some "ROBUST") = .none ∧
    dependencyCap .card (some "KNOWN-MECHANISM") = .none ∧
    dependencyCap .card (some "NOVEL-CANDIDATE") = .none ∧
    dependencyCap .crosslink (some "ESTABLISHED") = .rank .established ∧
    dependencyCap .attempt (some "ANALOGY-ONLY") = .rank .analogyOnly ∧
    dependencyCap .question (some "ESTABLISHED") = .none := by
  decide

end Atlas
