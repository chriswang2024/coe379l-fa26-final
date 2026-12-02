import Policy
import Lean
open Lean

def main : IO Unit := do
  let _raw ← (← IO.getStdin).readToEnd
  let response := Json.mkObj [("allowed", toJson false)]
  IO.println response.compress
