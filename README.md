# Proofolio
*Fall 2026, UT Austin COE 379L final project by Chris Wang and Aashvi Maithani*

You want to communicate your past coursework, projects, and experiences. Proofolio helps people ask about them, and learn about you!

Proofolio is a portfolio assistant designed to answer questions about a person's background, such as projects and experience, using details about that person's portfolio. Proofolio gives visitors the ability to have a conversation about the owner's portfolio, without the delay of emails, follow-ups, or long documents to parse.

> **"What experience does Chris have with Verilog?"**
> Answer: Chris lists Verilog as one of his programming and software skills on his résumé. He gained practical Verilog experience through ECE 316 (Digital Logic Design), where he worked on designs across structural, dataflow, and behavioral modeling styles in Labs 2 through 6. Specific projects and lab work involving Verilog include:
> - Building a 4-to-1 multiplexer in structural and behavioral Verilog with testbenches and simulation waveforms in Lab 2.
> - Designing a BCD-to-seven-segment decoder for the Basys 3 FPGA using structural Verilog built from gate primitives, along with a structural AND gate design, testbenches, and FPGA board constraint files in Lab 3.
> - Building a 4-bit ripple-carry adder from full-adder modules and a 4-bit carry-lookahead adder in Verilog, complete with testbenches, simulation waveforms, gate-level schematics, and delay trade-off analysis in Lab 5.

Proofolio looks for relevant chunks of the portfolio and uses them to prepare an evidence-based answer.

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

### Configure a LLM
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
