"""
Report generators — writes eval_report.md + eval_report.json to data/reports/.
"""
from __future__ import annotations

import json
import os
from datetime import datetime, timezone
from typing import Any, Dict


def generate_reports(summary: Dict[str, Any], output_dir: str) -> None:
    os.makedirs(output_dir, exist_ok=True)
    ts = datetime.now(timezone.utc).strftime("%Y%m%d_%H%M%S")
    md_path = os.path.join(output_dir, "eval_report.md")
    json_path = os.path.join(output_dir, "eval_report.json")
    # also write timestamped copies
    md_ts_path = os.path.join(output_dir, f"eval_report_{ts}.md")
    json_ts_path = os.path.join(output_dir, f"eval_report_{ts}.json")

    _write_markdown(summary, md_path)
    _write_markdown(summary, md_ts_path)
    _write_json(summary, json_path)
    _write_json(summary, json_ts_path)


def _write_json(summary: Dict[str, Any], path: str) -> None:
    with open(path, "w", encoding="utf-8") as f:
        json.dump(summary, f, indent=2, ensure_ascii=False)


def _write_markdown(summary: Dict[str, Any], path: str) -> None:
    status = "✅ PASS" if summary.get("overall_pass") else "❌ FAIL"
    lines = [
        "# RAG Customer Support Agent — Evaluation Report",
        "",
        f"> Generated: {datetime.now(timezone.utc).isoformat()}",
        "",
        f"## Overall Status: {status}",
        "",
        "| Metric | Score | Target |",
        "|--------|-------|--------|",
        f"| Faithfulness | **{summary['avg_faithfulness']}** | ≥ 0.75 |",
        f"| Answer Relevancy | **{summary['avg_answer_relevancy']}** | ≥ 0.65 |",
        f"| Citation Accuracy | **{summary['avg_citation_accuracy']}** | ≥ 0.65 |",
        f"| Citation Presence | **{summary['avg_citation_presence']}** | ≥ 0.80 |",
        f"| Pass Rate | **{summary['pass_rate']:.1%}** | — |",
        f"| Avg Latency | **{summary['avg_latency_seconds']}s** | — |",
        f"| Total Cases | {summary['total_cases']} | — |",
        "",
        "## Case Results",
        "",
        "| # | Category | Question | Faith | Rel | Cit | Status | Latency |",
        "|---|----------|----------|-------|-----|-----|--------|---------|",
    ]

    for case in summary.get("cases", []):
        q = case["question"].replace("|", "\\|")
        if len(q) > 50:
            q = q[:47] + "…"
        st = "✅" if case.get("passed") else "❌"
        lines.append(
            f"| {case['case_id']} | {case.get('category','')} | {q} "
            f"| {case['faithfulness']} | {case['answer_relevancy']} "
            f"| {case['citation_accuracy']} | {st} | {case['latency_seconds']}s |"
        )

    lines += ["", "## Detailed Case Breakdown", ""]

    for case in summary.get("cases", []):
        lines += [
            f"### Case #{case['case_id']} — {case['question']}",
            f"- **Category**: {case.get('category', 'n/a')}",
            f"- **Expected Sources**: `{case['expected_sources']}`",
            f"- **Retrieved Sources**: `{case['retrieved_sources']}`",
            f"- **Cited Sources**: `{case['cited_sources']}`",
            f"- **Groundedness**: score={case.get('groundedness',{}).get('score','?')}",
            "",
            "**Generated Answer:**",
            f"> {case['generated_answer'].replace(chr(10), ' ')}",
            "",
            "**Ground Truth:**",
            f"> {case['ground_truth'].replace(chr(10), ' ')}",
            "",
        ]

    with open(path, "w", encoding="utf-8") as f:
        f.write("\n".join(lines))


# Legacy compat shim used by old run_eval imports
def generate_markdown_report(summary: Dict[str, Any], output_path: str) -> None:
    output_dir = os.path.dirname(output_path) or "."
    generate_reports(summary, output_dir)
