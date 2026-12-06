import argparse
import csv
import json
from pathlib import Path
from time import perf_counter

from app.server.retrieval import load_corpus, LexicalRetriever


ROOT = Path(__file__).resolve().parents[2]
BENCHMARK = Path(__file__).resolve().parent


# calculate retrieval metrics for cases with expected evidence
def retrieval_metrics(expected, retrieved):
    if not expected:
        return None
    matches = set(expected) & set(retrieved)
    return {"hit": int(bool(matches)), "recall": len(matches) / len(set(expected))}


def mean(values):
    return sum(values) / len(values) if values else None


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--live", action="store_true")
    args = parser.parse_args()

    cases = json.loads((BENCHMARK / "benchmark_cases.json").read_text())
    passages = load_corpus(str(ROOT / "corpus" / "corpus.json"))
    retriever = LexicalRetriever(passages)
    corpus_ids = {p.id for p in passages}

    # validate expected evidence against the current corpus
    for case in cases:
        missing = set(case["expected_evidence"]) - corpus_ids
        if missing:
            raise ValueError(f'{case["id"]}: unknown evidence ids: {missing}')

    # import the live agent only when credentials are needed
    if args.live:
        from app.server.agent import run_agent, retrieved_passages
        from app.server.validator import validate_response

    records = []

    for case in cases:
        expected = case["expected_evidence"]
        start = perf_counter()
        results = retriever.retrieve(case["question"], k=5)
        elapsed = perf_counter() - start
        ids = [r.passage.id for r in results]

        record = {
            **case,
            "lexical_ids": ids,
            "lexical_latency_seconds": elapsed,
            "lexical_metrics": {
                str(k): retrieval_metrics(expected, ids[:k])
                for k in (1, 3, 5)
            }
        }

        if args.live:
            start = perf_counter()
            record["live"] = {
                "termination_reason": None,
                "proposed_response": None,
                "retrieved_ids": [],
                "tool_calls": None,
                "trace": [],
                "lean_accepted": False,
                "response": None,
                "error": None
            }
            live = record["live"]

            try:
                run = run_agent(case["question"], retriever)
                live["termination_reason"] = run.termination_reason
                live["proposed_response"] = run.response
                live["trace"] = [e.model_dump() for e in run.trace]
                live["tool_calls"] = len(run.trace)
                live["retrieved_ids"] = list(retrieved_passages(run.trace))
                if run.response is None:
                    live["error"] = run.termination_reason
                else:
                    response = validate_response(run)
                    live["lean_accepted"] = True
                    live["response"] = response.model_dump()
            except Exception as exc:
                live["error"] = type(exc).__name__ + ": " + str(exc)

            live["latency_seconds"] = perf_counter() - start
            live["retrieval_metrics"] = retrieval_metrics(
                expected, live["retrieved_ids"]
            )
            response = live["response"]
            live["status_correct"] = (
                response is not None
                and response["status"] == case["expected_status"]
            )

        records.append(record)
        print(case["id"], "completed", flush=True)

        # save progress after every question
        name = "live_results.json" if args.live else "lexical_results.json"
        (BENCHMARK / name).write_text(
            json.dumps(records, indent=2, ensure_ascii=False) + "\n"
        )

    eligible = [r for r in records if r["expected_evidence"]]
    summary = {"questions": len(records), "retrieval_cases": len(eligible)}
    for k in (1, 3, 5):
        for metric in ("hit", "recall"):
            summary[f"{metric}@{k}"] = mean([
                r["lexical_metrics"][str(k)][metric] for r in eligible
            ])
    summary["mean_lexical_latency_seconds"] = mean([
        r["lexical_latency_seconds"] for r in records
    ])

    if args.live:
        live_records = [r["live"] for r in records]
        accepted = [r for r in records if r["live"]["lean_accepted"]]
        unsupported = [r for r in records if r["expected_status"] == "abstain"]
        summary.update({
            "agent_completion_rate": mean([
                int(r["termination_reason"] == "model_finished") for r in live_records
            ]),
            "lean_acceptance_rate": len(accepted) / len(records),
            "status_accuracy": mean([int(r["status_correct"]) for r in live_records]),
            "unsupported_abstention_accuracy": mean([
                int(r["live"]["status_correct"]) for r in unsupported
            ]),
            "mean_live_latency_seconds": mean([r["latency_seconds"] for r in live_records]),
            "mean_tool_calls": mean([
                r["tool_calls"] for r in live_records if r["tool_calls"] is not None
            ]),
            "agent_evidence_recall": mean([
                r["live"]["retrieval_metrics"]["recall"] for r in eligible
            ])
        })

        # export responses for human assessment of factual support and completeness
        with (BENCHMARK / "manual_review.csv").open("w", newline="", encoding="utf-8") as f:
            fields = [
                "id", "question", "expected_points", "actual_response",
                "factual_accuracy", "completeness", "citation_grounding", "notes"
            ]
            writer = csv.DictWriter(f, fieldnames=fields)
            writer.writeheader()
            for r in records:
                writer.writerow({
                    "id": r["id"],
                    "question": r["question"],
                    "expected_points": "\n".join(r["expected_points"]),
                    "actual_response": json.dumps(r["live"]["response"], ensure_ascii=False),
                })

    name = "live_summary.json" if args.live else "lexical_summary.json"
    (BENCHMARK / name).write_text(json.dumps(summary, indent=2) + "\n")
    print(json.dumps(summary, indent=2))


if __name__ == "__main__":
    main()
