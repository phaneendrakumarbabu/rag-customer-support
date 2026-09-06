"""Evaluation routes — trigger run and fetch latest report."""
from __future__ import annotations

import json
import logging
import os
from pathlib import Path

from fastapi import APIRouter, BackgroundTasks, HTTPException

from src.api.schemas import EvalRunRequest, EvalSummaryResponse
from src.config import settings

logger = logging.getLogger(__name__)
router = APIRouter()

_latest_summary: dict = {}


@router.post("/api/evaluation/run", response_model=EvalSummaryResponse, tags=["evaluation"])
async def run_evaluation(req: EvalRunRequest, background_tasks: BackgroundTasks):
    """Trigger evaluation run (runs synchronously; returns result)."""
    try:
        from src.evaluation.run_eval import run_evaluation as _run
        summary = _run(eval_dataset_path=req.dataset_path)
        global _latest_summary
        _latest_summary = summary

        report_path = str(Path(settings.REPORTS_DIR) / "eval_report.md")
        return EvalSummaryResponse(
            **{k: v for k, v in summary.items() if k != "cases"},
            report_path=report_path,
            cases=summary.get("cases", []),
        )
    except FileNotFoundError as exc:
        raise HTTPException(status_code=404, detail=str(exc))
    except Exception as exc:
        logger.error("Evaluation failed: %s", exc)
        raise HTTPException(status_code=500, detail=f"Evaluation error: {exc}")


@router.get("/api/evaluation/latest", response_model=EvalSummaryResponse, tags=["evaluation"])
async def get_latest_evaluation():
    """Return the most recent evaluation summary (in-memory or from file)."""
    if _latest_summary:
        report_path = str(Path(settings.REPORTS_DIR) / "eval_report.md")
        return EvalSummaryResponse(
            **{k: v for k, v in _latest_summary.items() if k != "cases"},
            report_path=report_path,
            cases=_latest_summary.get("cases", []),
        )

    # Try loading from disk
    json_path = Path(settings.REPORTS_DIR) / "eval_report.json"
    if json_path.exists():
        try:
            data = json.loads(json_path.read_text())
            return EvalSummaryResponse(
                **{k: v for k, v in data.items() if k != "cases"},
                report_path=str(json_path.with_suffix(".md")),
                cases=data.get("cases", []),
            )
        except Exception as exc:
            logger.warning("Failed to load eval report from disk: %s", exc)

    raise HTTPException(status_code=404, detail="No evaluation results found. Run /api/evaluation/run first.")
