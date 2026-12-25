import Lean.Expr
import AtlasRules.Defeasible

/-!
# Ethics: which conclusions follow from which stated values

Step 5 of the long-term plan (docs/design/checking-kernel.md), last and smallest. A moral claim
enters as a defeasible argument (step 4) whose premises are **values**, each held by a named
tradition or person, never as facts. Lean then shows which conclusions follow from which stated
values. It never says which values are right: that is a theorem here, not a promise
(`rename_invariant`).

* **`Values who P`**: the proposition `P`, held as a value by `who` (a source id: a named tradition,
  text or person). Like `Cites`, it is `P` in a labelled wrapper (`Values.iff`), so nothing new is
  trusted. **`valuesOf`** reads the holders back out of a theorem's type, and the Lean workflow
  requires every theorem bound to an atlas link (a factual claim) to rest on no value at all.
* **`Ethic`**: moral arguments, each for or against a claim and resting on named values. A reader
  states which values they accept (`acc`). An argument that uses a value the reader does not accept
  is attacked by that rejection; arguments for and against the same claim attack each other.
* Proved: **`follows_from_values`**: an argument stands when the reader accepts all its values and
  every argument against it uses a value the reader does not accept.
  **`accepted_conflict_open`**: when the reader accepts the values on both sides, neither side
  stands: Lean does not break the tie. **`stands_needs_values`**: nothing stands on a value the
  reader rejects. **`rename_invariant`**: renaming the values (any one-to-one renaming) changes
  nothing, so no value is privileged by its name or its holder.
* Facts are untouched: `Defeasible.unattacked_in`; no moral argument attacks anything but another
  moral argument.

Nothing here raises a label or says what anyone ought to do. A conclusion holds relative to stated
values, the way a Lean proof holds relative to its premises.
-/

namespace Atlas

/-- `P`, held as a value by `who`. A value, not a fact. -/
structure Values (who : String) (P : Prop) : Prop where
  holds : P

theorem Values.iff {who : String} {P : Prop} : Values who P ↔ P := ⟨Values.holds, Values.mk⟩

open Lean in
/-- The holders of every `Values` written anywhere in an expression (a theorem's type). A holder
that is not a string literal is reported as `?`. -/
def valuesOf : Expr → List String
  | .app (.app (.const n _) s) p =>
      (if n == ``Atlas.Values then [match s with | .lit (.strVal v) => v | _ => "?"] else valuesOf s)
        ++ valuesOf p
  | .app f a => valuesOf f ++ valuesOf a
  | .forallE _ t b _ => valuesOf t ++ valuesOf b
  | .lam _ t b _ => valuesOf t ++ valuesOf b
  | .letE _ t v b _ => valuesOf t ++ valuesOf v ++ valuesOf b
  | .mdata _ e => valuesOf e
  | .proj _ _ e => valuesOf e
  | _ => []

namespace Defeasible

/-- Standing survives any renaming of the arguments that keeps who attacks whom. -/
theorem in_map {α β : Type} {F : AF α} {G : AF β} (f : α → β) (g : β → α) (hfg : ∀ y, f (g y) = y)
    (hatt : ∀ a b, G.att (f a) (f b) ↔ F.att a b) {a : α} (h : F.In a) : G.In (f a) := by
  induction h with
  | mk w _ hc ih =>
    apply in_of_defended
    intro b' hb'
    rw [← hfg b'] at hb' ⊢
    have hb := (hatt _ _).1 hb'
    exact ⟨f (w _ hb), ih _ hb, (hatt _ _).2 (hc _ hb)⟩

theorem in_iso {α β : Type} {F : AF α} {G : AF β} (f : α → β) (g : β → α)
    (hfg : ∀ y, f (g y) = y) (hgf : ∀ x, g (f x) = x)
    (hatt : ∀ a b, G.att (f a) (f b) ↔ F.att a b) (a : α) : F.In a ↔ G.In (f a) := by
  refine ⟨in_map f g hfg hatt, fun h => ?_⟩
  have hatt' : ∀ x y, F.att (g x) (g y) ↔ G.att x y := by
    intro x y; rw [← hatt, hfg, hfg]
  have := in_map g f hgf hatt' h
  rwa [hgf] at this

end Defeasible

namespace Ethics

open Defeasible

/-- A moral argument: for (`affirms`) or against a claim, resting on the named values. -/
structure MoralArg where
  claim : String
  affirms : Bool
  values : List String
  deriving DecidableEq, Repr

/-- A value: its id and who holds it (a source id). -/
structure Value where
  id : String
  heldBy : String
  deriving DecidableEq, Repr

/-- A set of moral arguments and the values they rest on. -/
structure Ethic where
  values : List Value
  args : List MoralArg

inductive EArg where
  | arg (m : MoralArg)
  | rejects (v : String)
  deriving DecidableEq, Repr

def conflicts (a b : MoralArg) : Prop := a.claim = b.claim ∧ a.affirms ≠ b.affirms

/-- Who attacks whom, given the values the reader accepts. -/
def Ethic.af (E : Ethic) (acc : String → Prop) : AF EArg where
  att
    | .rejects v, .arg m => ¬ acc v ∧ v ∈ m.values
    | .arg a, .arg b => a ∈ E.args ∧ b ∈ E.args ∧ conflicts a b
    | _, _ => False

section
variable (E : Ethic) (acc : String → Prop)

theorem rejects_unattacked (v : String) : ∀ b, ¬ (E.af acc).att b (.rejects v) := by
  intro b; cases b <;> simp [Ethic.af]

/-- Nothing stands on a value the reader rejects. -/
theorem stands_needs_values {m : MoralArg} (h : (E.af acc).In (.arg m)) : ∀ v ∈ m.values, acc v := by
  intro v hv
  apply Classical.byContradiction
  intro hn
  obtain ⟨c, -, hc⟩ := in_iff_defended.1 h (.rejects v) ⟨hn, hv⟩
  exact rejects_unattacked E acc v c hc

/-- An argument stands when the reader accepts all its values and every argument against it uses a
value the reader does not accept. -/
theorem follows_from_values {a : MoralArg} (hacc : ∀ v ∈ a.values, acc v)
    (hother : ∀ b ∈ E.args, conflicts b a → ∃ v ∈ b.values, ¬ acc v) : (E.af acc).In (.arg a) := by
  apply in_of_defended
  intro b hb
  cases b with
  | rejects v => exact absurd (hacc v hb.2) hb.1
  | arg b =>
    obtain ⟨v, hv, hn⟩ := hother b hb.1 hb.2.2
    exact ⟨.rejects v, unattacked_in (rejects_unattacked E acc v), hn, hv⟩

/-- When the reader accepts the values of an argument on each side of a claim, no argument on
that claim stands: Lean does not break the tie. -/
theorem accepted_conflict_open {a b : MoralArg} (ha : a ∈ E.args) (hb : b ∈ E.args)
    (hab : conflicts a b) (hacca : ∀ v ∈ a.values, acc v) (haccb : ∀ v ∈ b.values, acc v) :
    ∀ d ∈ E.args, d.claim = a.claim → ¬ (E.af acc).In (.arg d) := by
  -- every argument that stands is fully accepted, and the fully accepted argument on the other
  -- side attacks it; induction on why it stands
  suffices key : ∀ x, (E.af acc).In x → ∀ d, x = .arg d → d ∈ E.args → d.claim = a.claim → False by
    intro d hd hc h; exact key _ h d rfl hd hc
  intro x h
  induction h with
  | mk w hw hc ih =>
    rename_i x
    intro d hx hd hcl
    subst hx
    -- the argument on the other side from `d`, among `a` and `b`
    have : ∃ e ∈ E.args, conflicts e d ∧ ∀ v ∈ e.values, acc v := by
      by_cases hs : a.affirms = d.affirms
      · refine ⟨b, hb, ⟨?_, ?_⟩, haccb⟩
        · rw [hcl]; exact hab.1.symm
        · intro he; exact hab.2 (hs.trans he.symm)
      · exact ⟨a, ha, ⟨hcl.symm, hs⟩, hacca⟩
    obtain ⟨e, he, hed, hacce⟩ := this
    have hatt : (E.af acc).att (.arg e) (.arg d) := ⟨he, hd, hed⟩
    have hwin := hw _ hatt
    have hwatt := hc _ hatt
    cases hw' : w (.arg e) hatt with
    | rejects v =>
      rw [hw'] at hwatt
      exact hwatt.1 (hacce v hwatt.2)
    | arg d' =>
      rw [hw'] at hwatt hwin
      exact ih _ hatt d' hw' hwatt.1 (hwatt.2.2.1.trans (hed.1.trans hcl))

/-- Rename every value with a one-to-one renaming `σ` (inverse `τ`). -/
def MoralArg.rename (σ : String → String) (m : MoralArg) : MoralArg :=
  { m with values := m.values.map σ }

def Ethic.rename (σ : String → String) (E : Ethic) : Ethic :=
  { values := E.values.map fun v => { v with id := σ v.id }, args := E.args.map (MoralArg.rename σ) }

def EArg.rename (σ : String → String) : EArg → EArg
  | .arg m => .arg (m.rename σ)
  | .rejects v => .rejects (σ v)

theorem MoralArg.rename_rename {σ τ : String → String} (h : ∀ x, σ (τ x) = x) (m : MoralArg) :
    (m.rename τ).rename σ = m := by
  cases m with
  | mk c a vs =>
    simp only [MoralArg.rename, List.map_map]
    congr 1
    conv => rhs; rw [← List.map_id vs]
    exact List.map_congr_left (fun x _ => h x)

theorem EArg.rename_rename {σ τ : String → String} (h : ∀ x, σ (τ x) = x) (x : EArg) :
    (x.rename τ).rename σ = x := by
  cases x <;> simp [EArg.rename, MoralArg.rename_rename h, h]

/-- No value is privileged by its name or its holder: renaming the values one-to-one, and the
reader's acceptance with them, leaves the standing of every argument as it was. -/
theorem rename_invariant {σ τ : String → String} (hστ : ∀ x, σ (τ x) = x) (hτσ : ∀ x, τ (σ x) = x)
    (x : EArg) : (E.af acc).In x ↔ ((E.rename σ).af (fun v => acc (τ v))).In (x.rename σ) := by
  have inj : ∀ {a b : MoralArg}, a.rename σ = b.rename σ → a = b := by
    intro a b h
    have := congrArg (MoralArg.rename τ) h
    rwa [MoralArg.rename_rename hτσ, MoralArg.rename_rename hτσ] at this
  have mem : ∀ {m : MoralArg}, m.rename σ ∈ (E.rename σ).args ↔ m ∈ E.args := by
    intro m
    simp only [Ethic.rename, List.mem_map]
    exact ⟨fun ⟨b, hb, he⟩ => inj he ▸ hb, fun h => ⟨m, h, rfl⟩⟩
  have vmem : ∀ {v : String} {m : MoralArg}, σ v ∈ (m.rename σ).values ↔ v ∈ m.values := by
    intro v m
    simp only [MoralArg.rename, List.mem_map]
    refine ⟨fun ⟨w, hw, he⟩ => ?_, fun h => ⟨v, h, rfl⟩⟩
    have := congrArg τ he
    rw [hτσ, hτσ] at this
    exact this ▸ hw
  apply in_iso (EArg.rename σ) (EArg.rename τ) (EArg.rename_rename hστ) (EArg.rename_rename hτσ)
  intro a b
  cases a <;> cases b <;> simp only [EArg.rename, Ethic.af]
  · exact and_congr mem (and_congr mem (by simp [conflicts, MoralArg.rename]))
  · exact and_congr (by rw [hτσ]) vmem

end

end Ethics

end Atlas
