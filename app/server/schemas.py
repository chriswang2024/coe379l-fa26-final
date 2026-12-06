from typing import Annotated, Any, Literal
from pydantic import BaseModel, ConfigDict, Field, TypeAdapter


# individual passage from corpus
class Passage(BaseModel):
    model_config = ConfigDict(extra="forbid")

    id: str
    source: str
    title: str
    section: str
    text: str


# retrieved passage with its similarity score
class RetrievalResult(BaseModel):
    passage: Passage
    score: float


# question received from ui
class ChatRequest(BaseModel):
    model_config = ConfigDict(extra="forbid")

    question: str


# arguments for retrieval tool
class RetrievalRequest(BaseModel):
    model_config = ConfigDict(extra="forbid")

    query: str
    k: int = Field(default=3, ge=1, le=10)


# answer paragraph with citations
class Paragraph(BaseModel):
    text: str
    citations: list[str]


# structured response from llm
class ModelResponse(BaseModel):
    status: Literal["answer", "abstain"]
    paragraphs: list[Paragraph]


# request sent to lean checker
class CheckerRequest(BaseModel):
    response: ModelResponse
    retrieved_ids: list[str]


# result returned by lean checker
class CheckerResponse(BaseModel):
    allowed: bool


# final response sent to ui
class ChatResponse(BaseModel):
    status: Literal["answer", "abstain"]
    paragraphs: list[Paragraph]
    sources: list[Passage]


# base model that rejects unexpected decision fields
class DecisionModel(BaseModel):
    model_config = ConfigDict(extra="forbid")


# decision requesting retrieval of supporting evidence
class ToolCallDecision(DecisionModel):
    kind: Literal["tool_call"]
    tool: Literal["retrieve"]
    arguments: RetrievalRequest


# decision proposing a final answer or abstention
class FinalDecision(DecisionModel):
    kind: Literal["final"]
    response: ModelResponse


# distinguish decision types using the kind field
AgentDecision = Annotated[
    ToolCallDecision | FinalDecision,
    Field(discriminator="kind")
]


# validate model output against the allowed decision types
DecisionAdapter = TypeAdapter(AgentDecision)


# result of an attempted tool call
class ToolObservation(BaseModel):
    ok: bool
    tool: str
    data: dict[str, Any] = Field(default_factory=dict)
    error_code: str | None = None
    message: str | None = None


# record a tool decision and its resulting observation
class TraceEvent(BaseModel):
    step: int
    decision: dict[str, Any]
    observation: ToolObservation


# record the proposed response, execution trace, and termination reason
class AgentRun(BaseModel):
    response: dict[str, Any] | None = None
    trace: list[TraceEvent] = Field(default_factory=list)
    termination_reason: str