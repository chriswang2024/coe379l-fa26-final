import json
from pathlib import Path
from time import perf_counter

from app.server.retrieval import (
    load_corpus,
    LexicalRetriever,
    DenseRetriever
)
from .evaluate import retrieval_metrics, mean


ROOT = Path(__file__).resolve().parents[2]
BENCHMARK = Path(__file__).resolve().parent


# evaluate a retriever on the benchmark questions
def evaluate_retriever(retriever, cases):
    records = []

    for case in cases:
        expected = case["expected_evidence"]

        # exclude cases without expected evidence
        if not expected:
            continue

        start = perf_counter()
        results = retriever.retrieve(
            case["question"], k=5
        )
        elapsed = perf_counter() - start

        ids = [r.passage.id for r in results]

        records.append({
            "id": case["id"],
            "category": case["category"],
            "question": case["question"],
            "expected_evidence": expected,
            "retrieved_ids": ids,
            "latency_seconds": elapsed,
            "metrics": {
                str(k): retrieval_metrics(
                    expected, ids[:k]
                )
                for k in (1, 3, 5)
            }
        })

    summary = {
        "retrieval_cases": len(records)
    }

    # calculate average retrieval metrics
    for k in (1, 3, 5):
        for metric in ("hit", "recall"):
            summary[f"{metric}@{k}"] = mean([
                r["metrics"][str(k)][metric]
                for r in records
            ])

    summary["mean_latency_seconds"] = mean([
        r["latency_seconds"] for r in records
    ])

    return records, summary


def main():
    cases = json.loads(
        (BENCHMARK / "benchmark_cases.json").read_text()
    )

    passages = load_corpus(
        str(ROOT / "corpus" / "corpus.json")
    )

    corpus_ids = {p.id for p in passages}

    # validate expected evidence against the current corpus
    for case in cases:
        missing = set(case["expected_evidence"]) - corpus_ids
        if missing:
            raise ValueError(
                f'{case["id"]}: unknown evidence ids: {missing}'
            )

    # initialize both retrievers
    lexical = LexicalRetriever(passages)
    dense = DenseRetriever(passages)

    # warm up both retrievers before measuring latency
    lexical.retrieve("portfolio experience", k=5)
    dense.retrieve("portfolio experience", k=5)

    # evaluate both methods using the same questions
    lexical_records, lexical_summary = evaluate_retriever(
        lexical, cases
    )

    dense_records, dense_summary = evaluate_retriever(
        dense, cases
    )

    summary = {
        "corpus_passages": len(passages),
        "benchmark_questions": len(cases),
        "dense_model": "sentence-transformers/all-MiniLM-L6-v2",
        "lexical": lexical_summary,
        "dense": dense_summary
    }

    records = {
        "lexical": lexical_records,
        "dense": dense_records
    }

    # save individual retrieval results
    (BENCHMARK / "retrieval_comparison_results.json").write_text(
        json.dumps(records, indent=2, ensure_ascii=False) + "\n"
    )

    # save aggregate retrieval metrics
    (BENCHMARK / "retrieval_comparison_summary.json").write_text(
        json.dumps(summary, indent=2) + "\n"
    )

    print(json.dumps(summary, indent=2))


if __name__ == "__main__":
    main()