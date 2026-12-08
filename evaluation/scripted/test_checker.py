import json
import subprocess
from pathlib import Path

import pytest


ROOT = Path(__file__).resolve().parents[2]
CHECKER = ROOT / "checker" / ".lake" / "build" / "bin" / "portfolio_checker"


def check(raw_input):
    result = subprocess.run(
        [str(CHECKER)],
        input=raw_input,
        capture_output=True,
        text=True,
        timeout=10,
    )

    if result.returncode != 0:
        raise RuntimeError("lean_checker_error")

    return json.loads(result.stdout)


def request(response, retrieved_ids):
    return json.dumps({
        "response": response,
        "retrieved_ids": retrieved_ids,
    }) + "\n"


@pytest.mark.parametrize(
    ("response", "retrieved_ids", "expected"),
    [
        pytest.param(
            {
                "status": "answer",
                "paragraphs": [
                    {"text": "Chris built a timer.", "citations": ["timer"]}
                ],
            },
            ["timer"],
            True,
            id="valid-answer",
        ),
        pytest.param(
            {"status": "abstain", "paragraphs": []},
            [],
            True,
            id="valid-abstention",
        ),
        pytest.param(
            {
                "status": "answer",
                "paragraphs": [
                    {"text": "Chris built a timer.", "citations": []}
                ],
            },
            ["timer"],
            False,
            id="missing-citation",
        ),
        pytest.param(
            {
                "status": "answer",
                "paragraphs": [
                    {"text": "Chris built a timer.", "citations": ["other"]}
                ],
            },
            ["timer"],
            False,
            id="citation-not-retrieved",
        ),
        pytest.param(
            {
                "status": "answer",
                "paragraphs": [
                    {"text": "", "citations": ["timer"]}
                ],
            },
            ["timer"],
            False,
            id="empty-paragraph",
        ),
        pytest.param(
            {
                "status": "answer",
                "paragraphs": [
                    {"text": "First paragraph.", "citations": ["timer"]},
                    {"text": "Second paragraph.", "citations": ["other"]},
                ],
            },
            ["timer"],
            False,
            id="one-invalid-paragraph",
        ),
        pytest.param(
            {"status": "answer", "paragraphs": []},
            ["timer"],
            False,
            id="answer-without-paragraphs",
        ),
        pytest.param(
            {"status": "abstain", "paragraphs": [], "extra": "ignored"},
            [],
            True,
            id="extra-field",
        ),
        pytest.param(
            {"status": "unknown", "paragraphs": []},
            [],
            False,
            id="unknown-status",
        ),
        pytest.param(
            {
                "status": "answer",
                "paragraphs": [{"text": "Missing citations field."}],
            },
            ["timer"],
            False,
            id="missing-field",
        ),
        pytest.param(
            {
                "status": "answer",
                "paragraphs": [
                    {"text": "Wrong citation type.", "citations": "timer"}
                ],
            },
            ["timer"],
            False,
            id="wrong-field-type",
        ),
        pytest.param(
            {"status": "answer", "paragraphs": [
                {"text": "Two citations.", "citations": ["timer", "other"]}
            ]},
            ["timer"], False, id="one-valid-and-one-invalid-citation",
        ),
        pytest.param(
            {"status": "answer", "paragraphs": [
                {"text": "First paragraph.", "citations": ["timer"]},
                {"text": "Second paragraph.", "citations": ["project"]},
            ]},
            ["timer", "project"], True, id="multiple-valid-paragraphs",
        ),
        pytest.param(
            {"status": "answer", "paragraphs": [
                {"text": "A claim.", "citations": ["timer"]}
            ]},
            [], False, id="answer-with-no-retrieved-ids",
        ),
        pytest.param(
            {"status": "abstain", "paragraphs": [
                {"text": "A claim.", "citations": ["timer"]}
            ]},
            ["timer"], False, id="abstention-with-paragraph",
        ),
        pytest.param(
            {"status": "answer", "paragraphs": [
                {"text": "A claim.", "citations": ["Timer"]}
            ]},
            ["timer"], False, id="citation-case-mismatch",
        ),
        pytest.param(
            {"status": "answer", "paragraphs": [
                {"text": "   ", "citations": ["timer"]}
            ]},
            ["timer"], True, id="whitespace-only-paragraph",
        ),
    ],
)

def test_response(response, retrieved_ids, expected):
    result = check(request(response, retrieved_ids))
    assert result == {"allowed": expected}


def test_malformed_json():
    result = check('{"response":\n')
    assert result == {"allowed": False}


def test_wrong_retrieved_ids_type():
    raw = json.dumps({
        "response": {"status": "abstain", "paragraphs": []},
        "retrieved_ids": "timer",
    })
    assert check(raw) == {"allowed": False}


def test_missing_retrieved_ids():
    raw = json.dumps({
        "response": {"status": "abstain", "paragraphs": []},
    })
    assert check(raw) == {"allowed": False}
