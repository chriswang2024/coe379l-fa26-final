from typing import Literal
from pydantic import BaseModel, ConfigDict, Field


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


# question received from UI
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


# structured response from LLM
class ModelResponse(BaseModel):
    status: Literal["answer", "abstain"]
    paragraphs: list[Paragraph]


# request sent to Lean checker
class CheckerRequest(BaseModel):
    response: ModelResponse
    retrieved_ids: list[str]


# result returned by Lean checker
class CheckerResponse(BaseModel):
    allowed: bool


# final response sent to UI
class ChatResponse(BaseModel):
    status: Literal["answer", "abstain"]
    paragraphs: list[Paragraph]
    sources: list[Passage]