import Policy
import Lean
open Lean

def main : IO Unit := do
  let raw ← (← IO.getStdin).readToEnd

  let allowed :=
    match Json.parse raw with
    | .error _ => false
    | .ok request =>
      match request.getObjValAs? (List String) "retrieved_ids" with
      | .error _ => false
      | .ok retrievedIds =>
        match request.getObjVal? "response" with
        | .error _ => false
        | .ok response =>
          verify retrievedIds response

  let result := Json.mkObj [("allowed", toJson allowed)]
  IO.println result.compress
