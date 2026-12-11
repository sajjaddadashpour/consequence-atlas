import AtlasRules.WeakestLink

/-!
# The checker that runs on the real cards

`Doc` is one Atlas record as `verify/export_lean_input.py` exports it. The functions below mirror
`verify.weakest_link.analyse` step by step; `verify/tests/test_lean_rules.py` runs both on the
repository and requires the same answer.

`Check.sound` ties the running checker to the theorem in `WeakestLink`. It is conditional: if the
checker reports no flag, then along every chain of checked crosslinks in the graph it read, no claim
is stronger than the cap of what it rests on. (On the real graph today the checker reports 6 flags,
so the condition does not hold yet.)
-/

namespace Atlas.Check

structure Doc where
  id : String
  kind : Kind
  path : String
  label : Option String
  /-- `some` when the record has a typed `depends_on` list. -/
  dependsOn : Option (List String)
  /-- legacy untyped `a.refs` followed by `b.refs` -/
  refs : List String
  rivals : List String
  illustrates : List String
  rivalRole : Option String
  rivalSet : Option String
  rivalSetPresent : Bool
  addresses : Option String
  deriving Repr, Inhabited

section
variable (docs : List Doc)

/-- The record with this id (the last one, as Python's `{id: doc}` keeps the last). -/
def lookup (i : String) : Option Doc := docs.reverse.find? (·.id == i)

/-- The records the weakest link checks: crosslinks outside `examples/`. -/
def isChecked (d : Doc) : Bool := d.kind == .crosslink && !(d.path.startsWith "examples/")

def strengthOf (d : Doc) : Option Strength := d.label.bind Strength.ofString?

/-- Which references count as dependencies: typed `depends_on` when present; otherwise legacy refs
minus rivals and illustrations; a question hub depends on nothing. -/
def selectedDeps (d : Doc) : List String :=
  match d.dependsOn with
  | some ds => ds
  | none =>
      if d.rivalRole == some "question" then []
      else d.refs.filter (fun r => !(d.rivals.contains r) && !(d.illustrates.contains r))

def checked (i : String) : Option Strength :=
  match lookup docs i with
  | some d => if isChecked d then strengthOf d else none
  | none => none

def depsOf (i : String) : List String :=
  match lookup docs i with
  | some d => if isChecked d then selectedDeps d else []
  | none => []

def capOf (i : String) : Cap :=
  match lookup docs i with
  | some t => dependencyCap t.kind t.label
  | none => .none

def graph : Graph String := ⟨depsOf docs, checked docs, capOf docs⟩

def checkedIds : List String := (docs.filter isChecked).map (·.id)

/-- Edges that break the weakest-link rule, in the order Python reports them. -/
def flags : List (String × String) :=
  (checkedIds docs).flatMap fun a =>
    match checked docs a with
    | some s => (depsOf docs a).filterMap fun b =>
        if edgeOk s (capOf docs b) then none else some (a, b)
    | none => []

theorem lookup_mem {i : String} {d : Doc} (h : lookup docs i = some d) : d ∈ docs ∧ d.id = i := by
  unfold lookup at h
  have hm := List.mem_of_find?_eq_some h
  have hp := List.find?_some h
  exact ⟨List.mem_reverse.mp hm, by simpa using hp⟩

theorem checked_mem {i : String} {s : Strength} (h : checked docs i = some s) :
    i ∈ checkedIds docs := by
  unfold checked at h
  split at h
  · rename_i d hd
    obtain ⟨hmem, hid⟩ := lookup_mem docs hd
    by_cases hc : isChecked d
    · unfold checkedIds
      exact List.mem_map.mpr ⟨d, List.mem_filter.mpr ⟨hmem, hc⟩, hid⟩
    · simp [hc] at h
  · simp at h

/-- No flag means every local edge check passes. -/
theorem allOk_of_flags_nil (h : flags docs = []) : (graph docs).AllOk := by
  intro a s hs b hb
  have ha := checked_mem docs hs
  unfold flags at h
  have h1 := List.flatMap_eq_nil_iff.mp h a ha
  simp only [graph] at hs hb ⊢
  rw [hs] at h1
  have h2 := List.filterMap_eq_nil_iff.mp h1 b hb
  by_cases he : edgeOk s (capOf docs b) = true
  · exact he
  · simp [he] at h2

theorem capConsistent : (graph docs).CapConsistent := by
  intro b s hs
  simp only [graph, checked, capOf] at hs ⊢
  split at hs
  · rename_i d hd
    by_cases hc : isChecked d
    · simp only [hc, ite_true, strengthOf] at hs
      have hk : d.kind = .crosslink := by
        unfold isChecked at hc; simp at hc; exact hc.1
      cases hl : d.label with
      | none => simp [hl] at hs
      | some l =>
          rw [hl] at hs
          simp only [Option.bind] at hs
          simp [dependencyCap, hk, hs]
    · simp [hc] at hs
  · simp at hs

/-- **The checker is sound.** If `atlas-check` reports no weakest-link flag, then in the graph it
read no checked claim is stronger than the cap of anything it rests on through checked crosslinks,
at any depth. -/
theorem sound (h : flags docs = []) {a t : String} (hpath : (graph docs).Chain a t)
    {s c : Strength} (hs : (graph docs).strength a = some s) (hc : (graph docs).cap t = .rank c) :
    s ≤ c :=
  (graph docs).weakest_link (allOk_of_flags_nil docs h) (capConsistent docs) hpath hs hc

end

/-! ## Report counters and questions (not part of the proof; compared with Python by the test) -/

structure Flag where
  card : String
  label : String
  dependsOn : String
  itsLabel : Option String
  cap : Option String
  typed : Bool
  path : String

structure Report where
  flags : List Flag
  dead : List Flag
  hubRefsSkipped : Nat
  crossAxisRefs : Nat
  crossAxisCapped : Nat
  typedCards : Nat
  questions : List (String × QStatus × Nat)

def answersFor (crosslinks : List Doc) (qid : String) : List Doc :=
  crosslinks.filter fun d =>
    if d.rivalSet == some qid then d.rivalRole == some "rival"
    else !d.rivalSetPresent && d.addresses == some qid

def report (docs : List Doc) : Report := Id.run do
  let crosslinks := docs.filter isChecked
  let mut flags : Array Flag := #[]
  let mut dead : Array Flag := #[]
  let mut hub := 0
  let mut cross := 0
  let mut capped := 0
  let mut typed := 0
  for d in crosslinks do
    let some s := strengthOf d | continue
    let isTyped := d.dependsOn.isSome
    if isTyped then typed := typed + 1
    else if d.rivalRole == some "question" then
      hub := hub + d.refs.length
      continue
    for ref in selectedDeps d do
      let some t := lookup docs ref | continue
      let mk (cap : Option String) : Flag :=
        { card := d.id, label := s.toString, dependsOn := ref, itsLabel := t.label, cap,
          typed := isTyped, path := d.path }
      match dependencyCap t.kind t.label with
      | .none => cross := cross + 1
      | .dead => dead := dead.push (mk t.label)
      | .rank c =>
          if t.kind != .crosslink && t.kind != .attempt then capped := capped + 1
          if !edgeOk s (.rank c) then flags := flags.push (mk (some c.toString))
  let qs := (docs.filter (·.kind == .question)).map fun q =>
    let rs := answersFor crosslinks q.id
    (q.id, questionStatus (rs.map (·.label)), rs.length)
  return { flags := flags.toList, dead := dead.toList, hubRefsSkipped := hub, crossAxisRefs := cross,
           crossAxisCapped := capped, typedCards := typed, questions := qs }

/-! ## `depends_on` cycles: compute a level certificate, then re-check it -/

/-- Typed `depends_on` edges, as `verify/validate.py` builds them for the cycle check
(every crosslink with a typed list, self-references dropped). -/
def typedEdges (docs : List Doc) : List (String × List String) :=
  docs.filterMap fun d =>
    if d.kind == .crosslink then d.dependsOn.map (fun ds => (d.id, ds.filter (· != d.id))) else none

def depsIn (edges : List (String × List String)) (a : String) : List String :=
  ((edges.filter (·.1 == a)).map (·.2)).flatten

/-- Longest-path levels by relaxation; a graph with a cycle never settles. -/
def levels (edges : List (String × List String)) : Option (String → Nat) := Id.run do
  let mut lv : List (String × Nat) := []
  let get (lv : List (String × Nat)) (x : String) : Nat := ((lv.find? (·.1 == x)).map (·.2)).getD 0
  for _ in [0:edges.length + 2] do
    let next := edges.map fun (a, _) => (a, ((depsIn edges a).map (fun b => get lv b + 1)).foldl max 0)
    if next.all (fun (a, n) => get lv a == n) then
      return some (get lv)
    lv := next
  return none

/-- The certificate check that `Graph.no_cycle` needs. -/
def certOk (edges : List (String × List String)) (level : String → Nat) : Bool :=
  edges.all fun (a, _) => (depsIn edges a).all fun b => level b < level a

theorem no_cycle_of_cert (edges : List (String × List String)) (level : String → Nat)
    (h : certOk edges level = true) (a : String) :
    ¬ (Graph.Reach ⟨depsIn edges, fun _ => none, fun _ => .none⟩ a a) := by
  apply Graph.no_cycle (level := level)
  intro x y hy
  unfold certOk at h
  have hx : ∃ p ∈ edges, p.1 = x := by
    unfold depsIn at hy
    simp only [List.mem_flatten, List.mem_map, List.mem_filter] at hy
    obtain ⟨_, ⟨p, ⟨hp, hpx⟩, rfl⟩, _⟩ := hy
    exact ⟨p, hp, by simpa using hpx⟩
  obtain ⟨p, hp, rfl⟩ := hx
  have := List.all_eq_true.mp h p hp
  simpa using List.all_eq_true.mp this y hy

end Atlas.Check
