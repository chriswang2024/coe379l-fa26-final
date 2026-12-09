# Benchmark

The benchmark evaluates retrieval and the LLM's responses using 30 questions across six categories: direct, technical, multi-passage, career preferences, unsupported, and partially supported.

## Files

| File | Description |
| --- | --- |
| `benchmark_cases.json` | Benchmark questions, expected evidence, response statuses, and answer points. |
| `evaluate.py` | Runs lexical retrieval and live agent evaluations. |
| `compare_retrieval.py` | Compares lexical and dense retrieval. |
| `lexical_results.json` | Lexical retrieval results for each question. |
| `lexical_summary.json` | Overall lexical retrieval metrics. |
| `live_summary.json` | Overall live agent metrics. |
| `retrieval_comparison_results.json` | Results for each question using both retrieval methods. |
| `retrieval_comparison_summary.json` | Overall lexical and dense retrieval metrics. |
| `requirements.txt` | Additional dependencies for dense retrieval. |

## Running the benchmarks

Follow the setup instructions in the [project README](../../README.md).

Run all commands from the repository root.

### Lexical retrieval

```bash
python -m evaluation.benchmark.evaluate
```

### Live agent evaluation

Build the Lean checker and configure the LLM before running:

```bash
export LLM_REQUEST_INTERVAL="5"
python -m evaluation.benchmark.evaluate --live
```

The request interval helps avoid API rate limits. The web server does not need to be running.

### Lexical vs. dense retrieval

```bash
python -m pip install -r evaluation/benchmark/requirements.txt
python -m evaluation.benchmark.compare_retrieval
```

Dense retrieval uses the pretrained `all-MiniLM-L6-v2` model.

Only the live evaluation requires an LLM API key. Rerunning the benchmarks overwrites the corresponding results.

## Metrics

- Hit@k: whether at least one expected passage is found in the top k results.
- Recall@k: the fraction of expected passages found in the top k results.
- Agent completion rate: how often the agent produces a final response.
- Lean acceptance rate: the fraction of questions with responses accepted by Lean.
- Status accuracy: how often the response status matches the expected status.
- Unsupported abstention accuracy: how often the system correctly abstains on unsupported questions.
- Agent evidence recall: the fraction of expected evidence found across all retrieval calls, averaged across questions.

Retrieval metrics are calculated using the 25 questions with expected evidence.

## Results

### Retrieval comparison

| Metric | Lexical | Dense |
| --- | ---: | ---: |
| Hit@1 | 68% | 100% |
| Hit@3 | 100% | 100% |
| Hit@5 | 100% | 100% |
| Recall@1 | 64% | 90% |
| Recall@3 | 96% | 92% |
| Recall@5 | 98% | 98% |
| Average retrieval time | 0.50 ms | 5.43 ms |

Both methods achieved 98% Recall@5. Lexical retrieval was retained because of its comparable recall and lower retrieval time.

### Live agent evaluation

| Metric | Result |
| --- | ---: |
| Agent completion rate | 93.33% |
| Lean acceptance rate | 90% |
| Status accuracy | 90% |
| Unsupported abstention accuracy | 100% |
| Agent evidence recall | 98% |
| Average retrieval calls | 1.1 |
| Average response time | 10.38 seconds |

Live results and execution times may vary between runs.

**Citation:** Generative AI (ChatGPT) was used to assist with creating the benchmark questions.
