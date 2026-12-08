# Lean checker

The checker validates a model response. You can build it from this directory with
```bash
lake build
```

## Files

`Policy.lean` defines the response types, `validParagraph`,
`validResponse`, and has the executable `verify` function that is used to validate a response.

`Main.lean` reads a JSON request from standard input and prints a JSON
object containing an `allowed` Boolean.

## Rules
`validResponse` in `Policy.lean` states:

For a response with a status of `answer`:
- Must have at least one paragraph
- Each paragraph must satisfy `validParagraph` which means:
    - Each paragraph must have nonempty text and at least one citation
    - Every citation must match a retrieved ID

For a response with a status of `abstain`:
- Must have no paragraphs

Malformed JSON and other similar errors are rejected. Any extra fields in the response are ignored.

## Theorems
Two theorems show that the checker implements the policies correctly: `checkResponse_correct` and `verify_correct`.

`checkResponse_correct` proves that, for any response and list of retrieved IDs, `checkResponse` returns `true` if and only if `validResponse` is satisfied.

`verify_correct` proves that, for any input JSON and a list of retrieved IDs, `verify` will return `true` if and only if the JSON decodes into a `ModelResponse` that satisfies `validResponse`.
