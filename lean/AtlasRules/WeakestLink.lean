import AtlasRules.Labels

/-!
# The weakest link, as a theorem

`verify/weakest_link.py` and `verify/validate.py` check each `depends_on` edge **locally**: a
crosslink may be no stronger than the cap of each record it rests on. The promise the Atlas makes
is **global**: a claim is no stronger than the weakest thing anywhere beneath it.

`weakest_link` below proves that the local check gives the global promise, for any graph, and
`no_cycle` proves that a level assignment (which `atlas-check` computes and re-checks) rules out
`depends_on` cycles.
-/

namespace Atlas

/-- One edge check: a record labelled `la` resting on a target whose cap is `cap`. -/
def edgeOk (la : Strength) : Cap → Bool
  | .rank c => decide (la ≤ c)
  | .dead => true
  | .none => true

/-- A `depends_on` graph over record ids `α`.
* `deps a`: what `a` rests on (empty for records that are not checked);
* `strength a`: `some s` when `a` is a checked record (a crosslink on the strength axis);
* `cap b`: what `b` does to anything resting on it (`dependencyCap` of its kind and label). -/
structure Graph (α : Type) where
  deps : α → List α
  strength : α → Option Strength
  cap : α → Cap

namespace Graph

variable {α : Type} (g : Graph α)

/-- Every checked record passes the edge check on every record it rests on. -/
def AllOk : Prop :=
  ∀ a s, g.strength a = some s → ∀ b ∈ g.deps a, edgeOk s (g.cap b) = true

/-- A checked record caps whatever rests on it at its own label. -/
def CapConsistent : Prop :=
  ∀ b s, g.strength b = some s → g.cap b = .rank s

/-- A chain `a → … → t` along `depends_on` whose intermediate records are all checked. -/
inductive Chain : α → α → Prop
  | edge {a b : α} : b ∈ g.deps a → Chain a b
  | step {a b c : α} {sb : Strength} : b ∈ g.deps a → g.strength b = some sb → Chain b c → Chain a c

/-- **Weakest link.** If every local edge check passes, a checked claim is no stronger than the
cap of anything beneath it, however deep. -/
theorem weakest_link (hok : g.AllOk) (hcap : g.CapConsistent) {a t : α} (hpath : g.Chain a t) :
    ∀ {s c : Strength}, g.strength a = some s → g.cap t = .rank c → s ≤ c := by
  induction hpath with
  | edge hb =>
      intro s c hs hc
      have h := hok _ _ hs _ hb
      rw [hc] at h
      simpa [edgeOk] using h
  | @step a b t sb hb hsb _ ih =>
      intro s c hs hc
      have h := hok _ _ hs _ hb
      rw [hcap _ _ hsb] at h
      have h1 : s ≤ sb := by simpa [edgeOk] using h
      exact Strength.le_trans h1 (ih hsb hc)

/-- Corollary: a claim resting, at any depth, on a CONJECTURE (or on anything that caps at
CONJECTURE) is itself at most CONJECTURE. -/
theorem below_conjecture (hok : g.AllOk) (hcap : g.CapConsistent) {a t : α} (hpath : g.Chain a t)
    {s : Strength} (hs : g.strength a = some s) (ht : g.cap t = .rank .conjecture) :
    s ≤ .conjecture :=
  g.weakest_link hok hcap hpath hs ht

/-- Reachability along `depends_on`, through any records. -/
inductive Reach : α → α → Prop
  | edge {a b : α} : b ∈ g.deps a → Reach a b
  | trans {a b c : α} : Reach a b → Reach b c → Reach a c

/-- A level certificate: everything a record rests on sits strictly lower. -/
def LevelCert (level : α → Nat) : Prop := ∀ a, ∀ b ∈ g.deps a, level b < level a

theorem reach_lowers {level : α → Nat} (h : g.LevelCert level) {a b : α} (hr : g.Reach a b) :
    level b < level a := by
  induction hr with
  | edge hb => exact h _ _ hb
  | trans _ _ ih1 ih2 => exact Nat.lt_trans ih2 ih1

/-- **No cycle.** A graph with a level certificate has no `depends_on` cycle. -/
theorem no_cycle {level : α → Nat} (h : g.LevelCert level) (a : α) : ¬ g.Reach a a := by
  intro hr
  exact Nat.lt_irrefl _ (g.reach_lowers h hr)

end Graph

/-! ## Questions -/

inductive QStatus where
  | contested | answered | open
  deriving DecidableEq, Repr

def QStatus.toString : QStatus → String
  | .contested => "contested"
  | .answered => "answered"
  | .open => "open"

/-- ESTABLISHED and MAINSTREAM-HYPOTHESIS answers are evidence-backed. -/
def backed (l : Option String) : Bool :=
  l == some "ESTABLISHED" || l == some "MAINSTREAM-HYPOTHESIS"

/-- `question_status` in `verify/weakest_link.py`, on the labels of a question's answers. -/
def questionStatus (labels : List (Option String)) : QStatus :=
  match labels.filter backed with
  | [l] => if l == some "ESTABLISHED" then .answered else .open
  | [] => .open
  | _ :: _ :: _ => .contested

/-- A question is answered only by an ESTABLISHED answer. -/
theorem answered_needs_established (ls : List (Option String))
    (h : questionStatus ls = .answered) : some "ESTABLISHED" ∈ ls := by
  unfold questionStatus at h
  split at h
  · rename_i l hl
    by_cases he : l = some "ESTABLISHED"
    · subst he
      have : some "ESTABLISHED" ∈ ls.filter backed := by rw [hl]; simp
      exact (List.mem_filter.mp this).1
    · simp [he] at h
  · simp at h
  · simp at h

/-- **Ruling rivals out never answers a question by itself**: adding or removing answers that
are not evidence-backed never changes a question's status. -/
theorem unbacked_irrelevant (ls extra : List (Option String))
    (h : ∀ l ∈ extra, backed l = false) : questionStatus (ls ++ extra) = questionStatus ls := by
  have : extra.filter backed = [] := List.filter_eq_nil_iff.mpr (by simpa using h)
  simp [questionStatus, List.filter_append, this]

end Atlas
