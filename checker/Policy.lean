import Lean
open Lean

structure Paragraph where
  text : String
  citations : List String
  deriving FromJson, ToJson, Repr, DecidableEq

structure ModelResponse where
  status : String
  paragraphs : List Paragraph
  deriving FromJson, ToJson, Repr, DecidableEq

abbrev validParagraph (retrievedIds : List String) (p : Paragraph) : Prop :=
  p.text ≠ "" ∧
  p.citations ≠ [] ∧
  ∀ citation ∈ p.citations, citation ∈ retrievedIds

abbrev validResponse (retrievedIds : List String) (response : ModelResponse) : Prop :=
  -- answer case
  (response.status = "answer" ∧
  response.paragraphs ≠ [] ∧
  ∀ p ∈ response.paragraphs, validParagraph retrievedIds p)

  ∨

  -- abstain case
  (response.status = "abstain" ∧
  response.paragraphs = [])

def checkResponse (retrievedIds : List String) (response : ModelResponse) : Bool :=
  decide (validResponse retrievedIds response)

def verify (retrievedIds : List String) (x : Json) : Bool :=
  match (fromJson? x : Except String ModelResponse) with
  | .ok response => checkResponse retrievedIds response
  | .error _ => false
