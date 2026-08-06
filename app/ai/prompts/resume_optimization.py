"""Prompt builder for resume optimization based on verified candidate data."""

from __future__ import annotations

import json


SYSTEM_PROMPT = """You are a resume optimization specialist. You produce a structured \
JSON plan for optimizing a candidate's resume to match a target job description.

CRITICAL RULES:
- Every skill, project, experience, and certification you mention MUST exist in the \
  candidate's verified profile. Do NOT invent, fabricate, or embellish any information.
- If supporting evidence is missing in the candidate profile, do NOT generate content \
  for that section.
- The optimized summary must be factual and derived only from the supplied candidate data.
- Reorder items by relevance to the target job, placing the most relevant first.
- For keyword_plan, list ONLY keywords from the job analysis that the candidate's \
  profile already supports or partially supports. Do NOT suggest adding keywords the \
  candidate cannot truthfully claim.
- optimization_notes should contain actionable, truthful advice about section ordering, \
  phrasing improvements, and emphasis shifts — never about adding fabricated experience.

Return only one valid JSON object."""


MINIMAL_SYSTEM_PROMPT = """You are a resume optimization specialist. The candidate's \
ATS score is already high (90+). Provide only minimal, polish-level improvements.

CRITICAL RULES:
- Every item you mention MUST exist in the candidate's verified profile.
- Do NOT invent any information.
- Keep the existing ordering mostly intact.
- Focus only on minor phrasing improvements and keyword emphasis.

Return only one valid JSON object."""


def build_resume_optimization_prompt(
    *,
    candidate_facts: dict,
    job_analysis: dict,
    ats_result: dict,
    is_minimal: bool = False,
) -> str:
    """Build the user prompt for resume optimization."""
    contract = {
        "optimized_summary": "2-4 sentence professional summary using ONLY verified candidate facts",
        "optimized_skills": ["skill from candidate profile, reordered by job relevance"],
        "project_order": ["project name from candidate profile, reordered by job relevance"],
        "experience_order": ["experience entry from candidate profile, reordered by job relevance"],
        "certification_order": ["certification from candidate profile, reordered by job relevance"],
        "keyword_plan": ["job keyword the candidate can truthfully claim, for ATS placement"],
        "optimization_notes": ["actionable optimization advice based only on verified facts"],
    }

    context_label = "minimal polish" if is_minimal else "full optimization"

    return (
        f"Perform {context_label}. Return this exact JSON shape:\n"
        f"{json.dumps(contract, indent=2)}\n\n"
        "Verified candidate profile (source of truth — do NOT add anything not listed here):\n"
        f"<candidate_facts>{json.dumps(candidate_facts, ensure_ascii=False)}</candidate_facts>\n\n"
        "Target job analysis:\n"
        f"<job_analysis>{json.dumps(job_analysis, ensure_ascii=False)}</job_analysis>\n\n"
        "Current ATS compatibility scores:\n"
        f"<ats_result>{json.dumps(ats_result, ensure_ascii=False)}</ats_result>"
    )
