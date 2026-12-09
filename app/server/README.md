# Python server

The Python server handles chat requests, retrieves relevant passages from the corpus, communicates with the LLM, and validates responses using the Lean checker.

## Files

| File | Description |
| --- | --- |
| `main.py` | Runs the FastAPI server and serves the web interface. |
| `agent.py` | Runs the agent loop and records retrieval requests and results. |
| `llm.py` | Communicates with the LLM through an OpenAI-compatible API. |
| `prompts.py` | Defines the instructions and decision schema given to the LLM. |
| `retrieval.py` | Loads the corpus and implements lexical and dense retrieval. |
| `schemas.py` | Defines the Pydantic models used throughout the backend. |
| `validator.py` | Sends responses to the Lean checker and collects the cited passages. |
| `requirements.txt` | Lists the Python dependencies. |

## Running the server

Follow the setup instructions in the [project README](../../README.md).

From the repository root, run:

```bash
python -m uvicorn app.server.main:app --host 127.0.0.1 --port 8000
```

Open http://127.0.0.1:8000 to use the chatbot.

The optional `LLM_REQUEST_INTERVAL` environment variable sets a minimum interval between model requests to help avoid API rate limits. It defaults to 0 seconds.

## How it works

The LLM can request relevant passages or propose a final answer or abstention. Pydantic validates each decision before the server acts on it.

The server uses TF-IDF and cosine similarity for retrieval. Each retrieval call can return up to 10 passages (default: 3), and the agent is limited to 10 decision steps.

The server records the retrieved passages and sends their IDs, along with the proposed response, to the Lean checker. Only responses accepted by Lean are displayed to the user.

Dense retrieval is also implemented for comparison. See the [benchmark README](../../evaluation/benchmark/README.md) for instructions.

## API

The web interface sends questions to `POST /api/chat`. The server returns a validated answer or abstention with its supporting sources, or an error message if the request fails.

See the [integration specification](../../docs/integration-spec.md) for the request and response formats.
