import json
import subprocess
from pathlib import Path

from .agent import retrieved_passages
from .schemas import (
    AgentRun,
    ChatResponse,
    ModelResponse
)


# path to the compiled lean checker
CHECKER_PATH = (
    Path(__file__).resolve().parents[2]
    / "checker"
    / ".lake"
    / "build"
    / "bin"
    / "portfolio_checker"
)


# validate a proposed response using the lean checker
def validate_response(run: AgentRun) -> ChatResponse:

    # reject unsuccessful agent runs
    if run.response is None:
        raise RuntimeError(run.termination_reason)

    # collect evidence from successful retrieval observations
    passages = retrieved_passages(run.trace)

    # construct the request using the original response and trusted ids
    request = {
        "response": run.response,
        "retrieved_ids": list(passages.keys())
    }

    # execute the lean checker
    result = subprocess.run(
        [str(CHECKER_PATH)],
        input=json.dumps(request) + "\n",
        capture_output=True,
        text=True,
        timeout=10
    )

    # reject unsuccessful checker execution
    if result.returncode != 0:
        raise RuntimeError("lean_checker_failed")

    # parse the checker output
    verdict = json.loads(result.stdout)

    # reject responses not explicitly accepted by lean
    if not isinstance(verdict, dict) or verdict.get("allowed") is not True:
        raise ValueError("response_rejected")

    # parse the accepted model response
    response = ModelResponse.model_validate(run.response)

    # collect cited passages without duplicates
    sources = []
    seen: set[str] = set()

    for paragraph in response.paragraphs:
        for citation in paragraph.citations:

            if citation not in seen:
                sources.append(passages[citation])
                seen.add(citation)

    # construct the validated response for the ui
    return ChatResponse(
        status=response.status,
        paragraphs=response.paragraphs,
        sources=sources
    )