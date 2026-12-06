import logging
from pathlib import Path

from fastapi import FastAPI, Request
from fastapi.exceptions import RequestValidationError
from fastapi.responses import PlainTextResponse
from fastapi.staticfiles import StaticFiles

from .schemas import ChatRequest, ChatResponse
from .retrieval import load_corpus, LexicalRetriever
from .agent import run_agent
from .validator import validate_response


# locate project directories
ROOT = Path(__file__).resolve().parents[2]

CORPUS_PATH = ROOT / "corpus" / "corpus.json"
WEB_PATH = ROOT / "app" / "web"


# initialize corpus and retriever
passages = load_corpus(str(CORPUS_PATH))
retriever = LexicalRetriever(passages)


# initialize api
app = FastAPI(title="Proofolio")

logger = logging.getLogger(__name__)


# return plain text for invalid request bodies
@app.exception_handler(RequestValidationError)
async def invalid_request(
    request: Request,
    exc: RequestValidationError
):
    return PlainTextResponse(
        "Invalid chat request.",
        status_code=400
    )


# process a question and return a validated response
@app.post("/api/chat", response_model=ChatResponse)
def chat(request: ChatRequest):

    question = request.question.strip()

    # reject empty questions
    if not question:
        return PlainTextResponse(
            "Please enter a question.",
            status_code=400
        )

    try:

        # generate a proposed response and retrieval trace
        run = run_agent(question, retriever)

        # reject unsuccessful agent runs
        if run.response is None:
            logger.warning(
                "agent failed: %s",
                run.termination_reason
            )

            return PlainTextResponse(
                "Could not generate an answer. Please try again.",
                status_code=502
            )

        # validate the proposed response using lean
        response = validate_response(run)

        return response

    except Exception:

        # prevent unvalidated responses from reaching the ui
        logger.exception("chat request failed")

        return PlainTextResponse(
            "Could not verify the answer. Please try again.",
            status_code=500
        )


# serve the frontend
app.mount(
    "/",
    StaticFiles(
        directory=str(WEB_PATH),
        html=True
    ),
    name="web"
)