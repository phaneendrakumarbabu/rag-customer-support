"""
Evaluation runner — runs the agent over qa.json and writes reports.
Run:  python -m src.evaluation.run_eval
"""
from __future__ import annotations

import json
import logging
import os
import time
from pathlib import Path
from typing import Any, Dict, List

from src.config import settings
from src.evaluation.metrics import compute_metrics

# Ensure registries are populated
import src.ingestion.loaders          # noqa: F401
import src.ingestion.chunkers         # noqa: F401
import src.ingestion.embedder         # noqa: F401
import src.retrieval.retriever_manager  # noqa: F401
import src.generators.generator_manager  # noqa: F401

logger = logging.getLogger(__name__)


def _load_qa_dataset(path: str) -> List[Dict[str, Any]]:
    """Load qa.json (list) or qa_pairs.jsonl (JSON Lines)."""
    p = Path(path)
    if not p.exists():
        raise FileNotFoundError(f"Eval dataset not found: {path}")
    text = p.read_text(encoding="utf-8")
    if p.suffix == ".json":
        return json.loads(text)
    # JSONL
    return [json.loads(line) for line in text.splitlines() if line.strip()]


def run_evaluation(
    eval_dataset_path: str = "data/eval_set/qa.json",
    output_dir: str = settings.REPORTS_DIR,
) -> Dict[str, Any]:
    from src.agent.graph import run_agent
    from src.evaluation.report import generate_reports

    os.makedirs(output_dir, exist_ok=True)

    # Fall back to JSONL if JSON not found
    if not Path(eval_dataset_path).exists():
        alt = str(Path(eval_dataset_path).parent / "qa_pairs.jsonl")
        if Path(alt).exists():
            eval_dataset_path = alt
            logger.warning("qa.json not found; using %s", alt)

    logger.info("Loading eval dataset from '%s'…", eval_dataset_path)
    cases = _load_qa_dataset(eval_dataset_path)
    logger.info("Running %d test cases…", len(cases))

    results: List[Dict[str, Any]] = []
    metric_keys = ["faithfulness", "answer_relevancy", "citation_accuracy", "citation_presence"]
    aggregates: Dict[str, List[float]] = {k: [] for k in metric_keys}
    latencies: List[float] = []

    for idx, case in enumerate(cases, start=1):
        question = case.get("question", "")
        ground_truth = case.get("ground_truth_answer", case.get("answer", ""))
        expected_sources = case.get("expected_sources", [])
        category = case.get("category", "general")

        t0 = time.perf_counter()
        try:
            final_state = run_agent(question)
            latency = time.perf_counter() - t0

            answer = final_state.get("final_answer") or final_state.get("draft_answer", "")
            citations = final_state.get("citations", [])
            groundedness = final_state.get("groundedness", {})

            selected = final_state.get("selected_context", [])
            retrieved_sources = list({
                entry["chunk"].get("source_file", "") for entry in selected
            })
            cited_sources = list({c.get("source_file", "") for c in citations})

            is_grounded = groundedness.get("passed", False)
            g_score = groundedness.get("score", 0.5)

            metrics = compute_metrics(
                answer=answer,
                question=question,
                ground_truth=ground_truth,
                expected_sources=expected_sources,
                retrieved_sources=retrieved_sources,
                cited_sources=cited_sources,
                is_grounded=is_grounded,
                groundedness_score=g_score,
            )

            for k in metric_keys:
                aggregates[k].append(metrics[k])
            latencies.append(round(latency, 3))

            result = {
                "case_id": idx,
                "category": category,
                "question": question,
                "ground_truth": ground_truth,
                "generated_answer": answer,
                "expected_sources": expected_sources,
                "retrieved_sources": retrieved_sources,
                "cited_sources": cited_sources,
                "groundedness": groundedness,
                "latency_seconds": round(latency, 3),
                **metrics,
            }
            results.append(result)
            logger.info(
                "[%d/%d] faith=%.2f rel=%.2f cit=%.2f lat=%.1fs — %s",
                idx, len(cases),
                metrics["faithfulness"], metrics["answer_relevancy"],
                metrics["citation_accuracy"], latency, question[:50]
            )

        except Exception as exc:
            latency = time.perf_counter() - t0
            logger.error("[%d/%d] FAILED: %s — %s", idx, len(cases), question, exc)
            results.append({
                "case_id": idx,
                "category": category,
                "question": question,
                "ground_truth": ground_truth,
                "generated_answer": f"ERROR: {exc}",
                "expected_sources": expected_sources,
                "retrieved_sources": [],
                "cited_sources": [],
                "groundedness": {},
                "latency_seconds": round(latency, 3),
                "faithfulness": 0.0,
                "answer_relevancy": 0.0,
                "citation_accuracy": 0.0,
                "citation_presence": 0.0,
                "passed": False,
            })

    def avg(lst):
        return round(sum(lst) / len(lst), 3) if lst else 0.0

    summary = {
        "total_cases": len(cases),
        "completed": len([r for r in results if "ERROR" not in r.get("generated_answer", "")]),
        "avg_faithfulness": avg(aggregates["faithfulness"]),
        "avg_answer_relevancy": avg(aggregates["answer_relevancy"]),
        "avg_citation_accuracy": avg(aggregates["citation_accuracy"]),
        "avg_citation_presence": avg(aggregates["citation_presence"]),
        "avg_latency_seconds": avg(latencies),
        "pass_rate": round(sum(1 for r in results if r.get("passed")) / len(results), 3) if results else 0.0,
        "overall_pass": avg(aggregates["faithfulness"]) >= 0.75
            and avg(aggregates["answer_relevancy"]) >= 0.65,
        "cases": results,
    }

    generate_reports(summary, output_dir)
    logger.info("Evaluation complete → %s", output_dir)
    return summary


if __name__ == "__main__":
    import structlog
    structlog.configure()
    logging.basicConfig(level=logging.INFO, format="%(levelname)s  %(message)s")
    summary = run_evaluation()
    print(f"\n✅ Pass rate: {summary['pass_rate']:.1%}  |  "
          f"Faithfulness: {summary['avg_faithfulness']:.3f}  |  "
          f"Relevancy: {summary['avg_answer_relevancy']:.3f}")
