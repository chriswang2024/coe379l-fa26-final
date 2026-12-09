# Proofolio
*Fall 2026, UT Austin COE 379L final project by Chris Wang and Aashvi Maithani*

You want to communicate your past coursework, projects, and experiences. Proofolio helps people ask about them, and learn about you!

Proofolio is a portfolio assistant designed to answer questions about a person's background, such as projects and experience, using details about that person's portfolio. Proofolio gives visitors the ability to have a conversation about the owner's portfolio, without the delay of emails, follow-ups, or long documents to parse.

> **"What experience does Chris have with C++?" Answer:**
> Chris lists C++ among his programming and software skills on his résumé. He has applied C++ across several projects and coursework assignments, including building a Tetris game and a separate C++ engine prototype for an ECE 319H final project, writing Arduino C++ firmware combined with Python for a Celanese escape room project, developing a C++ interpreter for a small blip-file language in ECE 312H, and extending a C++ customer and inventory program with a CustomerDB class during ECE 312H.

Proofolio retrieves relevant passages from the portfolio and uses an LLM to generate an answer with citations or abstain when there is insufficient evidence. A Lean checker validates the response structure and ensures that all citations refer to passages retrieved during the current request. 

## Run locally
Proofolio runs a Python web server, a browser interface (the UI), and a Lean checker on your local machine. To generate answers, you need access to an OpenAI-compatible chat completions API.

### Prerequisites

- Git
- Python 3.10 or newer
- Lean `elan` toolchain manager
- API base URL, API key, and model name for an OpenAI-compatible inference service

Commands below assume macOS or Linux:

### Clone and install dependencies

```bash
git clone https://github.com/chriswang2024/coe379l-fa26-final.git

cd coe379l-fa26-final

python3 -m venv .venv

source .venv/bin/activate

python -m pip install --upgrade pip

python -m pip install -r app/server/requirements.txt
```

### Build the Lean checker
While still in a terminal at the project root, run:
```bash
cd checker
lake build
cd ..
```

### Configure an LLM
Set these variables in your terminal:
```bash
export LLM_BASE_URL="<your OpenAI-compatible API base URL>"
export LLM_API_KEY="<your API key>"
export LLM_MODEL="<your model name>"
```

### Start Proofolio
In a terminal, from the project root, run:
```bash
python -m uvicorn app.server.main:app --host 127.0.0.1 --port 8000
```

Open http://127.0.0.1:8000 and ask a question such as
“What did Chris build in Verilog?”

## Project Structure

| Folder | Purpose | Primary responsibility |
| --- | --- | --- |
| `app/web/` | Chat interface and citation display | Chris |
| `app/server/` | Python API, retrieval, and model integration | Aashvi |
| `checker/` | Lean validator, predicates, proof work, and checker tests | Chris |
| `corpus/` | Corpus used by retrieval | Chris |
| `evaluation/benchmark/` | Benchmark questions, expected evidence, and scoring | Aashvi |
| `evaluation/scripted/` | Scripted model responses and validation cases | Chris |
| `docs/` | Integration agreements and shared documentation | Both |
| `presentation/` | Demo and presentation materials | Both |
| `Proposal/` | Original proposal and flowchart | Both |
