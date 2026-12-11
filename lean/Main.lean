import Lean.Data.Json
import AtlasRules

/-!
`atlas-check INPUT.json`: reads the records `python3 -m verify.export_lean_input` writes, runs the
Lean rules, and prints the report as JSON (the same fields as `python3 -m verify.weakest_link --json`,
plus `typed_cycle_free`, the re-checked level certificate).
-/

open Lean Atlas Atlas.Check

def strs (j : Json) (k : String) : List String :=
  match j.getObjVal? k with
  | .ok (.arr a) => a.toList.filterMap fun x => x.getStr?.toOption
  | _ => []

def optStr (j : Json) (k : String) : Option String :=
  (j.getObjVal? k).toOption.bind fun x => x.getStr?.toOption

def parseDoc (j : Json) : Except String Doc := do
  let id ← j.getObjValAs? String "id"
  let kind ← j.getObjValAs? String "kind"
  let path ← j.getObjValAs? String "path"
  let dependsOn := match j.getObjVal? "depends_on" with
    | .ok (.arr _) => some (strs j "depends_on")
    | _ => none
  let rivalSetPresent := match j.getObjVal? "rival_set" with
    | .ok .null => false
    | .ok _ => true
    | .error _ => false
  return { id, kind := Kind.ofString kind, path, label := optStr j "label", dependsOn,
           refs := strs j "refs", rivals := strs j "rivals", illustrates := strs j "illustrates",
           rivalRole := optStr j "rival_role", rivalSet := optStr j "rival_set", rivalSetPresent,
           addresses := optStr j "addresses" }

def optJson : Option String → Json
  | some s => Json.str s
  | none => Json.null

def flagJson (f : Flag) (withCap : Bool) : Json :=
  Json.mkObj <| [("card", Json.str f.card), ("label", Json.str f.label),
    ("depends_on", Json.str f.dependsOn), ("its_label", optJson f.itsLabel)] ++
    (if withCap then [("cap", optJson f.cap)] else []) ++
    [("typed", Json.bool f.typed), ("path", Json.str f.path)]

def main (args : List String) : IO UInt32 := do
  let some file := args.head? | IO.eprintln "usage: atlas-check INPUT.json"; return 2
  let text ← IO.FS.readFile file
  let docs ← match Json.parse text >>= fun j => j.getArr? >>= fun a => a.toList.mapM parseDoc with
    | .ok d => pure d
    | .error e => IO.eprintln s!"atlas-check: {e}"; return 2
  let r := report docs
  let edges := typedEdges docs
  let acyclic := match levels edges with
    | some lv => certOk edges lv
    | none => false
  let qs := r.questions.map fun (id, st, n) =>
    Json.mkObj [("id", Json.str id), ("status", Json.str st.toString), ("answers", toJson n)]
  let out := Json.mkObj [
    ("flags", Json.arr (r.flags.map (flagJson · true)).toArray),
    ("dead_dependencies", Json.arr (r.dead.map (flagJson · false)).toArray),
    ("hub_refs_skipped", toJson r.hubRefsSkipped),
    ("cross_axis_refs", toJson r.crossAxisRefs),
    ("cross_axis_capped", toJson r.crossAxisCapped),
    ("typed_cards", toJson r.typedCards),
    ("questions", Json.arr qs.toArray),
    -- the proved `flags` and the printed report agree edge by edge, not only in number
    ("proved_flags_match_report", Json.bool (flags docs == r.flags.map (fun f => (f.card, f.dependsOn)))),
    ("typed_cycle_free", Json.bool acyclic)]
  IO.println out.pretty
  return 0
