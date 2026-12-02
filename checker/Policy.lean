import Lean
open Lean

structure Paragraph where
  text : String
  citations : List String
  deriving FromJson, ToJson, Repr

structure ModelResponse where
  status : String
  paragraphs : List Paragraph
  deriving FromJson, ToJson, Repr

#eval toJson ({ text := "An example paragraph", citations := ["example.id"] } : Paragraph)
