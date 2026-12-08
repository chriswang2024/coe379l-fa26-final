# Scripted checker cases

`test_checker.py` sends scripted JSON requests to the compiled Lean checker and compares the checker's `allowed` decision with the expected result. The cases test areas like response structure, citations, abstentions, and malformed requests.

## Running the tests

From the repository root, install the Python dependencies and build the checker first, see the [README at the project root](../../README.md). Then run:

```bash
python -m pytest evaluation/scripted/test_checker.py -v
```

## Cases that are tested

“Accept” means the checker should output `{"allowed": true}`; “reject” means `{"allowed": false}`.

| Case | Description | Expected |
| --- | --- | --- |
| `valid-answer` | A nonempty paragraph cites a retrieved ID. | Accept |
| `valid-abstention` | An abstention has no paragraphs or retrieved IDs. | Accept |
| `missing-citation` | An answer paragraph has no citations. | Reject |
| `citation-not-retrieved` | A citation is absent from the retrieved IDs. | Reject |
| `empty-paragraph` | An answer paragraph has empty text. | Reject |
| `one-invalid-paragraph` | One of two paragraphs cites an unretrieved ID. | Reject |
| `answer-without-paragraphs` | An answer has no paragraphs. | Reject |
| `extra-field` | An abstention includes an extra response field. | Accept |
| `unknown-status` | The response has an unsupported status. | Reject |
| `missing-field` | A paragraph is missing its citations field. | Reject |
| `wrong-field-type` | Citations are a string instead of an array. | Reject |
| `one-valid-and-one-invalid-citation` | A paragraph cites one retrieved and one unretrieved ID. | Reject |
| `multiple-valid-paragraphs` | Both paragraphs cite retrieved IDs. | Accept |
| `answer-with-no-retrieved-ids` | An answer cites an ID when none were retrieved. | Reject |
| `abstention-with-paragraph` | An abstention contains a paragraph. | Reject |
| `citation-case-mismatch` | A citation differs from a retrieved ID in capitalization. | Reject |
| `test_malformed_json` | The request is not valid JSON. | Reject |
| `test_wrong_retrieved_ids_type` | `retrieved_ids` is a string instead of an array. | Reject |
| `test_missing_retrieved_ids` | The request omits `retrieved_ids`. | Reject |
