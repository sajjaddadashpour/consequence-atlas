/-!
# Defeasible reasoning: what stands on present evidence

Step 4 of the long-term plan (docs/design/checking-kernel.md). History, philosophy and ethics argue
by "on present evidence, X; withdrawn if Y". This file embeds that kind of reasoning in Lean without
trusting anything new: an argument framework (arguments and an attack relation, after Dung 1995),
and its **grounded extension**, the arguments that stand on present evidence.

* `AF.In` is the grounded extension, defined as an inductive predicate, so it exists by
  construction. **`in_iff_defended`**: it is a fixed point of "every attacker is beaten by
  something that stands". **`in_least`**: it lies inside every set closed under that rule, so it
  is the least fixed point, and **`in_unique`**: any set with both properties is it.
* **`unattacked_in`**: an argument nothing attacks always stands. Proved, borrowed and measured
  results enter as such arguments: nothing here can attack them, so adding a defeater withdraws
  defeasible conclusions only and never touches the strict layers beneath them.
* **`blocked`**: an argument that answers every attack on itself keeps everything it attacks
  from standing; if it also attacks itself it never stands (`blocked_self`).

Then a rival set of the atlas (`RivalSet`): the named rivals, the explicit "other / not yet
proposed" branch, the relation (exclusive or combinable), and each rival's `breaks_if` test. A
rival is attacked by its test once the test is met (`met`), and in an exclusive set every member
attacks every other. The "other" branch attacks itself: it is never a conclusion, only a standing
objection. Proved for every rival set, whatever tests are met:

* **`exclusive_nothing_stands`**: in an exclusive set no member ever stands. Ruling rivals out
  never confirms a survivor by elimination, the atlas rule for rival sets.
* **`met_beaten`** / **`exclusive_unmet_open`**: a rival whose test is met is beaten; in an
  exclusive set a rival whose test is not met is neither standing nor beaten (open, `contested`).
* **`combinable_stands_iff`**: in a combinable set a rival stands exactly while its test is not met.
  So meeting a test withdraws a conclusion that stood before (**`combinable_withdrawn`**): the
  reasoning is defeasible, unlike every layer below it.
* **`other_never_stands`**: the "other" branch never stands, in either kind of set.

Standing is not a label. Nothing here raises a label; it says what follows from the tests as
recorded, the way a Lean proof says what follows from its premises.
-/

namespace Atlas.Defeasible

/-- An argument framework: arguments of type `α` and who attacks whom. -/
structure AF (α : Type) where
  att : α → α → Prop

variable {α : Type}

/-- `a` is defended by `S`: every attacker of `a` is attacked by something in `S`. -/
def AF.Defended (F : AF α) (S : α → Prop) (a : α) : Prop :=
  ∀ b, F.att b a → ∃ c, S c ∧ F.att c b

/-- The grounded extension: what stands on present evidence. The least set closed under
"defended by what stands". (The constructor carries, for each attacker, the argument that answers
it, so the definition is a plain inductive one; `in_iff_defended` restates it with `∃`.) -/
inductive AF.In (F : AF α) : α → Prop
  | mk {a : α} (w : ∀ b, F.att b a → α) (hw : ∀ b h, F.In (w b h)) (hc : ∀ b h, F.att (w b h) b) :
      F.In a

/-- `a` is beaten: something that stands attacks it. -/
def AF.Beaten (F : AF α) (a : α) : Prop := ∃ c, F.In c ∧ F.att c a

theorem defended_mono {F : AF α} {S T : α → Prop} (h : ∀ x, S x → T x) {a : α}
    (hd : F.Defended S a) : F.Defended T a := fun b hb =>
  let ⟨c, hc, hcb⟩ := hd b hb
  ⟨c, h c hc, hcb⟩

theorem in_of_defended {F : AF α} {a : α} (hd : F.Defended F.In a) : F.In a :=
  .mk (fun b h => (hd b h).choose) (fun b h => (hd b h).choose_spec.1)
    (fun b h => (hd b h).choose_spec.2)

/-- The grounded extension is a fixed point. -/
theorem in_iff_defended {F : AF α} {a : α} : F.In a ↔ F.Defended F.In a :=
  ⟨fun h => by cases h with | mk w hw hc => exact fun b hb => ⟨w b hb, hw b hb, hc b hb⟩,
   in_of_defended⟩

/-- It is the least: it lies inside every set closed under being defended. -/
theorem in_least {F : AF α} {S : α → Prop} (hS : ∀ a, F.Defended S a → S a) {a : α}
    (h : F.In a) : S a := by
  induction h with
  | mk w _ hc ih => exact hS _ fun b hb => ⟨w b hb, ih b hb, hc b hb⟩

/-- And it is the only set that is both closed under being defended and inside every such set. -/
theorem in_unique {F : AF α} {T : α → Prop} (hT : ∀ a, F.Defended T a → T a)
    (hleast : ∀ S : α → Prop, (∀ a, F.Defended S a → S a) → ∀ a, T a → S a) (a : α) :
    T a ↔ F.In a :=
  ⟨hleast F.In (fun _ => in_of_defended) a, in_least hT⟩

/-- An argument nothing attacks always stands. -/
theorem unattacked_in {F : AF α} {a : α} (h : ∀ b, ¬ F.att b a) : F.In a :=
  in_of_defended fun b hb => absurd hb (h b)

/-- An unattacked argument beats whatever it attacks. -/
theorem beaten_of_unattacked {F : AF α} {d a : α} (hd : ∀ b, ¬ F.att b d) (h : F.att d a) :
    F.Beaten a :=
  ⟨d, unattacked_in hd, h⟩

/-- An argument that answers every attack on itself keeps everything it attacks from standing. -/
theorem blocked {F : AF α} {o : α} (hback : ∀ c, F.att c o → F.att o c) :
    ∀ a, F.In a → ¬ F.att o a := by
  intro a h
  induction h with
  | mk w _ hc ih =>
    intro hoa
    exact ih o hoa (hback _ (hc o hoa))

theorem blocked_self {F : AF α} {o : α} (hself : F.att o o) (hback : ∀ c, F.att c o → F.att o c) :
    ¬ F.In o :=
  fun h => blocked hback o h hself

/-! ## Rival sets -/

inductive Relation where
  | exclusive
  | combinable
  deriving DecidableEq, Repr

/-- A rival set as the atlas records it: its question, relation, "other" branch, named rivals,
each rival's `breaks_if` test word for word, and the rivals whose test the atlas records as met
(status `killed`). -/
structure RivalSet where
  question : String
  relation : Relation
  other : String
  rivals : List String
  breaksIf : List (String × String)
  killed : List String

/-- The tests met as the atlas records them today. -/
def RivalSet.recorded (s : RivalSet) : String → Prop := (· ∈ s.killed)

def RivalSet.members (s : RivalSet) : List String := s.other :: s.rivals

/-- The other branch is not also a named rival. -/
def RivalSet.WellFormed (s : RivalSet) : Prop := s.other ∉ s.rivals

/-- The arguments: each member's claim, and each rival's `breaks_if` test. -/
inductive Arg where
  | member (id : String)
  | test (id : String)
  deriving DecidableEq, Repr

/-- Who attacks whom, given which tests are met. -/
def RivalSet.af (s : RivalSet) (met : String → Prop) : AF Arg where
  att
    | .test t, .member r => met t ∧ t = r ∧ r ∈ s.rivals
    | .member a, .member b => a ∈ s.members ∧ b ∈ s.members ∧
        ((s.relation = .exclusive ∧ a ≠ b) ∨ (a = s.other ∧ b = s.other))
    | _, _ => False

section
variable (s : RivalSet) (met : String → Prop)

theorem test_unattacked (t : String) : ∀ b, ¬ (s.af met).att b (.test t) := by
  intro b; cases b <;> simp [RivalSet.af]

theorem other_mem : s.other ∈ s.members := List.mem_cons_self ..

theorem other_answers (hw : s.WellFormed) :
    ∀ c, (s.af met).att c (.member s.other) → (s.af met).att (.member s.other) c := by
  intro c h
  cases c with
  | test t => simp only [RivalSet.af] at h; exact absurd (h.2.1 ▸ h.2.2) hw
  | member a =>
    simp only [RivalSet.af] at h
    obtain ⟨ha, -, hx | ⟨rfl, -⟩⟩ := h
    · exact ⟨other_mem s, ha, .inl ⟨hx.1, Ne.symm hx.2⟩⟩
    · exact ⟨other_mem s, other_mem s, .inr ⟨rfl, rfl⟩⟩

theorem other_self : (s.af met).att (.member s.other) (.member s.other) := by
  exact ⟨other_mem s, other_mem s, .inr ⟨rfl, rfl⟩⟩

/-- The "other" branch never stands, in either kind of set. -/
theorem other_never_stands (hw : s.WellFormed) : ¬ (s.af met).In (.member s.other) :=
  blocked_self (other_self s met) (other_answers s met hw)

/-- In an exclusive set no member ever stands, whatever tests are met: ruling rivals out never
confirms a survivor by elimination. -/
theorem exclusive_nothing_stands (hx : s.relation = .exclusive) (hw : s.WellFormed) {m : String}
    (hm : m ∈ s.members) : ¬ (s.af met).In (.member m) := by
  intro h
  apply blocked (other_answers s met hw) _ h
  refine ⟨other_mem s, hm, ?_⟩
  by_cases e : s.other = m
  · exact .inr ⟨rfl, e.symm⟩
  · exact .inl ⟨hx, e⟩

/-- A rival whose test is met is beaten. -/
theorem met_beaten {r : String} (hm : met r) (hr : r ∈ s.rivals) : (s.af met).Beaten (.member r) :=
  beaten_of_unattacked (test_unattacked s met r) ⟨hm, rfl, hr⟩

/-- In an exclusive set, a rival whose test is not met is open: neither standing nor beaten. -/
theorem exclusive_unmet_open (hx : s.relation = .exclusive) (hw : s.WellFormed) {r : String}
    (hr : r ∈ s.rivals) (hn : ¬ met r) :
    ¬ (s.af met).In (.member r) ∧ ¬ (s.af met).Beaten (.member r) := by
  refine ⟨exclusive_nothing_stands s met hx hw (List.mem_cons_of_mem _ hr), ?_⟩
  rintro ⟨c, hc, hcr⟩
  cases c with
  | test t => simp only [RivalSet.af] at hcr; exact hn (hcr.2.1 ▸ hcr.1)
  | member a =>
    simp only [RivalSet.af] at hcr
    exact exclusive_nothing_stands s met hx hw hcr.1 hc

/-- In a combinable set a rival stands exactly while its test is not met. -/
theorem combinable_stands_iff (hc : s.relation = .combinable) (hw : s.WellFormed) {r : String}
    (hr : r ∈ s.rivals) : (s.af met).In (.member r) ↔ ¬ met r := by
  constructor
  · intro h hm
    -- the met test attacks the rival, and nothing can answer the test
    obtain ⟨c, -, hct⟩ := in_iff_defended.1 h (.test r) ⟨hm, rfl, hr⟩
    exact test_unattacked s met r c hct
  · intro hn
    apply unattacked_in
    intro b hb
    cases b with
    | test t => simp only [RivalSet.af] at hb; exact hn (hb.2.1 ▸ hb.1)
    | member a =>
      simp only [RivalSet.af] at hb
      obtain ⟨-, -, ⟨hx, -⟩ | ⟨-, rfl⟩⟩ := hb
      · rw [hc] at hx; cases hx
      · exact hw hr

/-- Meeting a test withdraws a conclusion that stood: the reasoning is defeasible. -/
theorem combinable_withdrawn (hc : s.relation = .combinable) (hw : s.WellFormed) {r : String}
    (hr : r ∈ s.rivals) (hn : ¬ met r) :
    (s.af met).In (.member r) ∧ ¬ (s.af (fun t => met t ∨ t = r)).In (.member r) :=
  ⟨(combinable_stands_iff s met hc hw hr).2 hn,
   fun h => (combinable_stands_iff s _ hc hw hr).1 h (.inr rfl)⟩

end

end Atlas.Defeasible
