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

-- checkResponse returns true if and only if validResponse is satisfied
theorem checkResponse_correct (ids : List String) (response : ModelResponse) :
    checkResponse ids response = true ↔ validResponse ids response := by
  simp [checkResponse]

-- for some input Json and list of retrieved IDs, verify returns true
-- if and only if the Json parses and validResponse is satisfied
theorem verify_correct (ids : List String) (x : Json) :
    verify ids x = true ↔ ∃ response : ModelResponse,
    fromJson? x = .ok response ∧ validResponse ids response := by
  cases h : (fromJson? x : Except String ModelResponse) with
  | error _ => simp [verify, h]
  | ok response => simp [verify, h, checkResponse_correct]


-- EXAMPLES:
def exampleIds : List String := ["project.timer.overview"]

def goodResponse : ModelResponse := {
  status := "answer"
  paragraphs := [
    {
      text := "Chris built a timer."
      citations := ["project.timer.overview"]
    }
  ]
}

def badResponse : ModelResponse := {
  status := "answer"
  paragraphs := [
    {
      text := "Chris built a timer."
      citations := ["project.unknown"]
    }
  ]
}

def abstainResponse : ModelResponse := {
  status := "abstain"
  paragraphs := []
}

def missingCitationResponse : ModelResponse := {
  status := "answer"
  paragraphs := [
    {
      text := "Chris built a timer."
      citations := []
    }
  ]
}

#eval verify exampleIds (toJson goodResponse)            -- true
#eval verify exampleIds (toJson badResponse)             -- false
#eval verify [] (toJson abstainResponse)                   -- true
#eval verify exampleIds (toJson missingCitationResponse)  -- false
