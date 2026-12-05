# Proofolio
*Fall 2026, UT Austin COE 379L final project by Chris Wang and Aashvi Maithani*

You want to communicate your past coursework, projects, and experiences. Proofolio helps people ask about them, and learn about you!

Proofolio is a portfolio assistant designed to answer questions about a person's background, such as projects and experience, using details about that person's portfolio. Proofolio gives visitors the ability to have a conversation about the owner's portfolio, without the delay of emails, follow-ups, or long documents to parse.

> **"What experience does Chris have with Verilog?**
> Answer:

Proofolio looks for relevant chunks of the portfolio and uses them to prepare an evidence-based answer.

## Project Structure

| Folder | Purpose | Primary responsibility |
| --- | --- | --- |
| `app/web/` | Chat interface and citation display | Chris |
| `app/server/` | Python API, retrieval, and model integration | Aashvi |
| `checker/` | Lean validator, predicates, proof work, and checker tests | Chris |
| `corpus/` | Owner-approved corpus used by retrieval | Chris, both use it |
| `evaluation/benchmark/` | Benchmark questions, expected evidence, and scoring | Aashvi, both review |
| `evaluation/scripted/` | Scripted model responses and validation cases | Chris |
| `docs/` | Integration agreements and shared documentation | Both |
| `presentation/` | Demo and presentation materials | Both |
| `Proposal/` | Original proposal and flowchart | Both |
