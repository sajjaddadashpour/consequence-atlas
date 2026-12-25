import AtlasRules.Cites
import Lean.Environment

/-!
# Which layer a result rests on

Step 3 of the long-term plan (docs/design/checking-kernel.md). Every bound theorem rests on one of
three layers, from strongest to weakest:

* **core**: Lean's own logic and the definitions in its statement, nothing borrowed;
* **borrowed**: at least one hypothesis is a `Cites src P`, a fact taken from a named source;
* **measured**: at least one hypothesis says a value lies in a range (`x ∈ Interval.around v r`,
  from `AtlasRules/Interval.lean`) outside any `Cites`. A source reports v and u; "the true value
  is within k·u" is an assumption beyond what it says, so this is the weakest layer.

`layerOf` reads the layer from a theorem's type, the way `citesOf` reads its sources: it looks only
at the hypotheses (the binders of the `∀`), never at the conclusion, since a conclusion about a
range ("Wyler's value is outside it") assumes nothing.

**What the layer does not see.** A number written into a definition (`α₀ = 1/137.035999`, `β₀`,
`me`, d7's `kB`) is not a hypothesis, so it does not lower the layer: `D9.stable_iff` reads core
although it is stated with d9's `me`. Such numbers are flagged separately: **`numbersOf`** finds
every `Rat`-valued definition under `Atlas` that a theorem's type reaches, at any depth, and each
`lean:` entry lists them under `numbers:`, checked by the Lean workflow. A layer says what the
hypotheses borrow or assume; `numbers:` says what the statement takes from definitions. Turning a
defined number into a cited hypothesis (as `Measured.Alpha.z_dirac` does for α) is how it moves
into a layer.

**`weakest_layer`** is the weakest-link rule of `WeakestLink.lean`, applied to layers: if every
record's mark is no stronger than its own layer and no stronger than the mark of anything it rests
on (a local check, made edge by edge), then its mark is no stronger than the layer of anything
anywhere beneath it, at any depth. The kernel (`verify/kernel.py`) computes marks that pass the
local check, and a test checks them against it on the real graph.
-/

namespace Atlas

inductive Layer where
  | core
  | borrowed
  | measured
  deriving DecidableEq, Repr

namespace Layer

/-- Strength: core 2, borrowed 1, measured 0. -/
def rank : Layer → Nat
  | core => 2
  | borrowed => 1
  | measured => 0

instance : LE Layer := ⟨fun a b => a.rank ≤ b.rank⟩

instance (a b : Layer) : Decidable (a ≤ b) := inferInstanceAs (Decidable (a.rank ≤ b.rank))

theorem le_def {a b : Layer} : a ≤ b ↔ a.rank ≤ b.rank := Iff.rfl

theorem le_refl (a : Layer) : a ≤ a := Nat.le_refl _

theorem le_trans {a b c : Layer} (h₁ : a ≤ b) (h₂ : b ≤ c) : a ≤ c := Nat.le_trans h₁ h₂

theorem rank_injective {a b : Layer} (h : a.rank = b.rank) : a = b := by
  cases a <;> cases b <;> first | rfl | (simp [rank] at h)

/-- The order is total, and `measured ≤ borrowed ≤ core`. -/
theorem le_total (a b : Layer) : a ≤ b ∨ b ≤ a := Nat.le_total _ _

theorem order : measured ≤ borrowed ∧ borrowed ≤ core := by decide

/-- The weaker of two layers. -/
def weaker (a b : Layer) : Layer := if a.rank ≤ b.rank then a else b

theorem weaker_le_left (a b : Layer) : weaker a b ≤ a := by
  unfold weaker; split <;> simp_all [le_def] <;> omega

theorem weaker_le_right (a b : Layer) : weaker a b ≤ b := by
  unfold weaker; split <;> simp_all [le_def]

theorem le_weaker {c a b : Layer} (ha : c ≤ a) (hb : c ≤ b) : c ≤ weaker a b := by
  unfold weaker; split <;> assumption

/-- The weakest layer in a list; `core` for none (nothing borrowed, nothing measured). -/
def weakest : List Layer → Layer
  | [] => core
  | a :: rest => weaker a (weakest rest)

theorem weakest_le {ls : List Layer} {l : Layer} (h : l ∈ ls) : weakest ls ≤ l := by
  induction ls with
  | nil => cases h
  | cons a rest ih =>
    cases h with
    | head => exact weaker_le_left _ _
    | tail _ h' => exact le_trans (weaker_le_right _ _) (ih h')

theorem le_weakest {c : Layer} {ls : List Layer} (h : ∀ l ∈ ls, c ≤ l) (hc : c ≤ core) :
    c ≤ weakest ls := by
  induction ls with
  | nil => exact hc
  | cons a rest ih =>
    exact le_weaker (h a (List.mem_cons_self ..)) (ih fun l hl => h l (List.mem_cons_of_mem _ hl))

/-- A non-empty list's weakest layer is one of its members. -/
theorem weakest_mem {ls : List Layer} (h : ls ≠ []) : weakest ls ∈ ls := by
  induction ls with
  | nil => exact absurd rfl h
  | cons a rest ih =>
    simp only [weakest, weaker]
    split
    · exact List.mem_cons_self ..
    · cases rest with
      | nil => rename_i hlt; cases a <;> simp [weakest, rank] at hlt
      | cons b rest' => exact List.mem_cons_of_mem _ (ih (by simp))

end Layer

/-! ## The weakest-link rule for layers -/

/-- What each record rests on, and the layer of its own bound theorems. -/
structure LayerGraph (α : Type) where
  deps : α → List α
  own : α → Layer

/-- `c` lies beneath `a`: equal to it, or beneath something `a` rests on. -/
inductive LayerGraph.Beneath {α : Type} (g : LayerGraph α) : α → α → Prop
  | refl (a : α) : g.Beneath a a
  | step {a b c : α} : b ∈ g.deps a → g.Beneath b c → g.Beneath a c

/-- The local check, one record and one edge at a time. -/
def LayerGraph.LocalOk {α : Type} (g : LayerGraph α) (mark : α → Layer) : Prop :=
  ∀ a, mark a ≤ g.own a ∧ ∀ b ∈ g.deps a, mark a ≤ mark b

/-- Local checks give the global promise: a record's mark is no stronger than the layer of
anything beneath it, at any depth. -/
theorem weakest_layer {α : Type} {g : LayerGraph α} {mark : α → Layer} (h : g.LocalOk mark)
    {a c : α} (hb : g.Beneath a c) : mark a ≤ g.own c := by
  induction hb with
  | refl a => exact (h a).1
  | step hdep _ ih => exact Layer.le_trans ((h _).2 _ hdep) ih

/-! ## Reading a theorem's layer from its type -/

open Lean in
/-- Whether an expression mentions a constant from `Atlas.Interval` outside any `Cites`. -/
def mentionsRange : Expr → Bool
  | .app (.app (.const n _) s) p =>
      if n == ``Atlas.Cites then false else mentionsRange s || mentionsRange p
  | .app f a => mentionsRange f || mentionsRange a
  | .const n _ => (`Atlas.Interval).isPrefixOf n
  | .forallE _ t b _ => mentionsRange t || mentionsRange b
  | .lam _ t b _ => mentionsRange t || mentionsRange b
  | .letE _ t v b _ => mentionsRange t || mentionsRange v || mentionsRange b
  | .mdata _ e => mentionsRange e
  | .proj _ _ e => mentionsRange e
  | _ => false

open Lean in
/-- The layer one hypothesis puts a theorem on. -/
def hypothesisLayer (t : Expr) : Layer :=
  if mentionsRange t then .measured else if (citesOf t).isEmpty then .core else .borrowed

open Lean in
/-- The layer a theorem rests on, read from its type: the weakest layer of its hypotheses. -/
def layerOf : Expr → Layer
  | .forallE _ t b _ => Layer.weaker (hypothesisLayer t) (layerOf b)
  | .mdata _ e => layerOf e
  | _ => .core

open Lean in
/-- The definitions under `Atlas` reached from an expression (`numbersOf` keeps the `Rat`-valued
ones: the outside numbers a statement uses), following definitions to any depth (`fuel` bounds the depth).
`layerOf` reads hypotheses only, so a measured value written into a definition (`α₀`, `β₀`, `me`)
would otherwise pass unseen; each `lean:` entry lists these under `numbers:`, and the Lean workflow
requires the list to equal what this finds. -/
def definedNumbers (env : Environment) : Nat → Expr → NameSet → NameSet
  | 0, _, seen => seen
  | fuel + 1, e, seen =>
    e.getUsedConstants.foldl (init := seen) fun acc c =>
      if acc.contains c || !((`Atlas).isPrefixOf c) then acc
      else match env.find? c with
        | some (.defnInfo d) => definedNumbers env fuel d.value (acc.insert c)
        | _ => acc

open Lean in
/-- The outside numbers of a theorem's type, sorted. -/
def numbersOf (env : Environment) (e : Expr) : List String :=
  ((definedNumbers env 64 e {}).toList.filter fun c =>
    match env.find? c with
    | some (.defnInfo d) => d.type == mkConst ``Rat
    | _ => false).map toString |>.mergeSort (· ≤ ·)

def Layer.name : Layer → String
  | .core => "core"
  | .borrowed => "borrowed"
  | .measured => "measured"

end Atlas
