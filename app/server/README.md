# Python server

The Python server handles the chat API, evidence retrieval, LLM integration, and response validation using the Lean checker. It also serves the web interface.

## Files

| File | Purpose |
| --- | --- |
| `main.py` | Initializes the FastAPI server, loads the corpus, handles chat requests, and serves the web interface. |
| `agent.py` | Implements the bounded agent loop, executes retrieval requests, and records tool decisions and observations in an execution trace. |
| `llm.py` | Communicates with an LLM through an OpenAI-compatible API. |
| `prompts.py` | Defines the system prompt and provides the model with the decision schema. |
| `retrieval.py` | Loads the corpus and implements lexical and dense retrieval. |
| `schemas.py` | Defines Pydantic models for passages, requests, agent decisions, observations, and responses. |
| `validator.py` | Sends the proposed response and retrieved passage IDs to the Lean checker and constructs the validated response with its supporting sources. |
| `requirements.txt` | Python dependencies required to run the server. |

## Running the server

Follow the setup instructions in the [project README](../../README.md) to install the Python dependencies, build the Lean checker, and configure the LLM.

From the repository root, run:

```bash
python -m uvicorn app.server.main:app --host 127.0.0.1 --port 8000
```

Open http://127.0.0.1:8000 to use the chatbot.

### LLM configuration

The following environment variables must be set before starting the server:

| Variable | Description |
| --- | --- |
| `LLM_BASE_URL` | Base URL of the OpenAI-compatible inference service. |
| `LLM_API_KEY` | API key for the inference service. |
| `LLM_MODEL` | Model name used by the inference service. |
| `LLM_REQUEST_INTERVAL` | Optional minimum interval between model requests in seconds (default: 0). |

For services with API rate limits, a request interval can be configured:

```bash
export LLM_REQUEST_INTERVAL="5"
```

## Retrieval and agent execution

The server loads `corpus/corpus.json` at startup and uses lexical retrieval with TF-IDF, unigrams and bigrams, and cosine similarity.

The LLM can request retrieval or propose a final response. Each decision is validated using Pydantic before execution. A retrieval request returns up to `k` passages, where `k` is between 1 and 10 (default: 3).

The agent runs for a maximum of 10 decision steps and records retrieval results in an execution trace. The final response and retrieved passage IDs are passed to the Lean checker. Only accepted responses are returned to the user.

Dense retrieval using `all-MiniLM-L6-v2` is also implemented for comparison with lexical retrieval. Instructions for running this comparison are in the [benchmark README](../../evaluation/benchmark/README.md).

## API

The web interface sends questions to `POST /api/chat`.

Example request:

```json
{
  "question": "What experience does Chris have with C++?"
}
```

The server returns a validated JSON response containing `status`, `paragraphs`, and `sources`.

Unsuccessful requests return a plain-text error message:

| HTTP status | Description |
| --- | --- |
| 200 | Validated answer or abstention. |
| 400 | Empty question or invalid request. |
| 502 | Agent execution failed. |
| 500 | Response validation or internal server error. |

See the [integration specification](../../docs/integration-spec.md) for the complete request and response formats.
