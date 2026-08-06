"""Prompt builder for explanatory ATS compatibility narrative."""

from __future__ import annotations

import json


SYSTEM_PROMPT = """You explain a deterministic ATS compatibility result.
Return only one valid JSON object. Do not alter, estimate, or recalculate scores. Do not
claim the candidate has a skill, technology, education, or experience absent from the
provided candidate facts. Provide concise, actionable, factual statements only."""


def build_ats_narrative_prompt(*, candidate_facts: dict, deterministic_result: dict) -> str:
    """Build a prompt limited to score explanation and improvement guidance."""
    contract = {
        "strengths": ["candidate fact supported strength"],
        "weaknesses": ["gap identified by deterministic comparison"],
        "suggestions": ["truthful improvement suggestion without inventing experience"],
    }
    return (
        "Return this exact JSON object shape:\n"
        f"{json.dumps(contract, indent=2)}\n\n"
        "Verified candidate facts:\n"
        f"<candidate_facts>{json.dumps(candidate_facts, ensure_ascii=False)}</candidate_facts>\n\n"
        "Deterministic ATS result; do not change these values:\n"
        f"<ats_result>{json.dumps(deterministic_result, ensure_ascii=False)}</ats_result>"
    )
