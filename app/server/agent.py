import json

from openai import OpenAIError
from pydantic import ValidationError

from .llm import generate_text
from .retrieval import LexicalRetriever
from .prompts import initialize_messages
from .schemas import (
    Passage,
    DecisionAdapter,
    ToolCallDecision,
    FinalDecision,
    ToolObservation,
    TraceEvent,
    AgentRun
)


# construct a failed agent run with a termination reason
def _failed(trace: list[TraceEvent], reason: str) -> AgentRun:
    return AgentRun(
        response=None,
        trace=trace,
        termination_reason=reason
    )


# execute a bounded decision-action-observation loop
def run_agent(
    question: str,
    retriever: LexicalRetriever,
    max_steps: int = 10
) -> AgentRun:

    # initialize messages and execution trace
    messages = initialize_messages(question)
    trace: list[TraceEvent] = []

    # limit the number of model decisions
    for step in range(1, max_steps + 1):

        # request a structured decision from the model
        try:
            raw_output = generate_text(
                messages,
                max_tokens=1000
            )

        except (OpenAIError, RuntimeError) as e:
            print(f"model request failed: {type(e).__name__}: {e}")
            return _failed(trace, "model_request_failed")

        # parse and validate the proposed decision
        try:
            data = json.loads(raw_output)
            decision = DecisionAdapter.validate_python(data)

        except (ValidationError, ValueError, TypeError):
            return _failed(trace, "invalid_model_decision")

        # return the original proposed response and execution trace
        if isinstance(decision, FinalDecision):
            return AgentRun(
                response=data["response"],
                trace=trace,
                termination_reason="model_finished"
            )

        # reject unsupported decision types
        if not isinstance(decision, ToolCallDecision):
            return _failed(trace, "invalid_model_decision")

        # execute the validated retrieval request
        try:
            results = retriever.retrieve(
                query=decision.arguments.query,
                k=decision.arguments.k
            )

            # construct a successful retrieval observation
            observation = ToolObservation(
                ok=True,
                tool=decision.tool,
                data={
                    "passages": [
                        result.model_dump()
                        for result in results
                    ]
                }
            )

        except Exception:
            # construct a failed retrieval observation
            observation = ToolObservation(
                ok=False,
                tool=decision.tool,
                error_code="retrieval_failed"
            )

        # record the tool decision and observation
        event = TraceEvent(
            step=step,
            decision=decision.model_dump(),
            observation=observation
        )

        trace.append(event)

        # terminate execution after a retrieval failure
        if not observation.ok:
            return _failed(trace, "retrieval_failed")

        # append the serialized decision to the message history
        messages.append({
            "role": "assistant",
            "content": json.dumps(decision.model_dump())
        })

        # provide the retrieval observation to the model
        messages.append({
            "role": "user",
            "content": (
                "Retrieval tool observation:\n"
                + json.dumps(observation.model_dump())
            )
        })

    # return explicit failure when the step limit is exceeded
    return _failed(trace, "maximum_steps_exceeded")


# collect original passages from successful retrieval observations
def retrieved_passages(trace: list[TraceEvent]) -> dict[str, Passage]:
    passages: dict[str, Passage] = {}

    for event in trace:

        # exclude unsuccessful or unrelated tool observations
        if event.observation.tool != "retrieve" or not event.observation.ok:
            continue

        # extract and validate each retrieved passage
        for result in event.observation.data.get("passages", []):
            passage = Passage.model_validate(result["passage"])
            passages[passage.id] = passage

    return passages