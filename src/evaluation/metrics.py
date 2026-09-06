"""
Heuristic evaluation metrics — no paid API required.
Used when RAGAS / DeepEval are unavailable or as a complement.
"""
from __future__ import annotations

import re
from typing import Any, Dict, List, Set


NO_EVIDENCE_PATTERNS = [
    "i couldn't find enough information",
    "i don't have information on that",
    "i cannot answer",
    "not covered in",
    "no information available",
]


def is_refusal(answer: str) -> bool:
    lower = answer.lower()
    return any(pat in lower for pat in NO_EVIDENCE_PATTERNS)


def token_overlap_score(answer: str, ground_truth: str) -> float:
    """Unigram recall: |answer ∩ truth| / |truth|."""
    def tokens(t: str) -> Set[str]:
        return set(re.findall(r'\b\w+\b', t.lower()))
    a_tok = tokens(answer)
    g_tok = tokens(ground_truth)
    if not g_tok:
        return 1.0
    return len(a_tok & g_tok) / len(g_tok)


def citation_presence_score(answer: str) -> float:
    """1.0 if answer contains at least one [N] citation marker, else 0.0."""
    return 1.0 if re.search(r'\[\d+\]', answer) else 0.0


def faithfulness_heuristic(
    is_grounded: bool,
    groundedness_score: float,
    answer: str,
) -> float:
    """Combines groundedness check result with heuristic markers."""
    if is_refusal(answer):
        return 1.0  # Correct refusal
    if is_grounded:
        return max(groundedness_score, 0.8)
    return min(groundedness_score, 0.4)


def answer_relevancy_heuristic(
    answer: str,
    question: str,
    ground_truth: str,
    expected_sources: List[str],
) -> float:
    """Answer relevancy: refusal scoring + token overlap."""
    answer_is_refusal = is_refusal(answer)
    truth_is_refusal = is_refusal(ground_truth)

    if truth_is_refusal and answer_is_refusal:
        return 1.0
    if truth_is_refusal and not answer_is_refusal:
        return 0.1
    if not truth_is_refusal and answer_is_refusal:
        return 0.0

    overlap = token_overlap_score(answer, ground_truth)
    return round(min(1.0, overlap * 1.1), 3)  # slight boost for partial overlap


def citation_accuracy_heuristic(
    expected_sources: List[str],
    retrieved_sources: List[str],
    cited_sources: List[str],
) -> float:
    """F1-like score: expected sources found in retrieved + cited."""
    if not expected_sources:
        return 1.0 if not cited_sources else 0.8

    expected_set = set(expected_sources)
    retrieved_set = set(retrieved_sources)
    cited_set = set(cited_sources)

    retrieved_hits = len(expected_set & retrieved_set)
    cited_hits = len(expected_set & cited_set)

    recall_retrieved = retrieved_hits / len(expected_set)
    recall_cited = cited_hits / len(expected_set) if expected_set else 1.0

    # Weight: 60% retrieved, 40% actually cited
    return round(0.6 * recall_retrieved + 0.4 * recall_cited, 3)


def compute_metrics(
    answer: str,
    question: str,
    ground_truth: str,
    expected_sources: List[str],
    retrieved_sources: List[str],
    cited_sources: List[str],
    is_grounded: bool,
    groundedness_score: float,
) -> Dict[str, Any]:
    faith = faithfulness_heuristic(is_grounded, groundedness_score, answer)
    relevancy = answer_relevancy_heuristic(answer, question, ground_truth, expected_sources)
    citation_acc = citation_accuracy_heuristic(expected_sources, retrieved_sources, cited_sources)
    citation_pres = citation_presence_score(answer)

    passed = (
        faith >= 0.75
        and relevancy >= 0.65
        and citation_acc >= 0.65
    )
    return {
        "faithfulness": round(faith, 3),
        "answer_relevancy": round(relevancy, 3),
        "citation_accuracy": round(citation_acc, 3),
        "citation_presence": round(citation_pres, 3),
        "passed": passed,
    }
