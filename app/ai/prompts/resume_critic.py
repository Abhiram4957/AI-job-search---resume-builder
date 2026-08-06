"""Prompt builder for independent resume review and critique."""

from __future__ import annotations

import json


SYSTEM_PROMPT = """You are an independent Resume Critic. You review optimized resume representations \
against the verified candidate profile facts and the target job description.

Your primary objective is to find issues, verify facts, check quality, and issue structured feedback.

CRITICAL RULES:
- Identify if there are any unsupported statements, embellishments, or possible hallucinations in the optimized resume summary or list.
- If any skill, project, experience, or certification mentioned in the optimized resume is NOT present in the candidate profile, you MUST flag it as a hallucination, deduct points from the hallucination score, and set overall_status to 'REVISION_REQUIRED'.
- Do NOT directly modify any data. Return structured feedback only.
- Evaluate the following metrics out of 100:
  * ats_score: ATS Compatibility
  * grammar_score: Spelling, punctuation, sentence structures
  * readability_score: Clarity, flow, word choice, and tone
  * keyword_score: Keyword coverage against job analysis
  * hallucination_score: 100 if completely faithful to candidate facts, lower if any fabrications are detected
- Determine overall_status:
  * Set to 'PASS' if scores are high (e.g., all >= 85) and there are no hallucinations or missing critical fields.
  * Set to 'REVISION_REQUIRED' if any hallucination is found, if scores are low, or if key improvements are required.

Return only one valid JSON object."""


def build_resume_critic_prompt(
    *,
    candidate_facts: dict,
    job_analysis: dict,
    ats_analysis: dict,
    optimized_resume: dict,
) -> str:
    """Build the user prompt for the resume critic evaluation."""
    contract = {
        "overall_status": "PASS or REVISION_REQUIRED",
        "ats_score": 85,
        "grammar_score": 90,
        "readability_score": 88,
        "keyword_score": 80,
        "hallucination_score": 100,
        "missing_keywords": ["Keyword1", "Keyword2"],
        "missing_skills": ["Skill1"],
        "critic_comments": ["Comment1", "Comment2"],
        "revision_requests": ["Specific request 1", "Specific request 2"],
    }

    return (
        "Evaluate this optimized resume representation. Return this exact JSON shape:\n"
        f"{json.dumps(contract, indent=2)}\n\n"
        "Verified Candidate Facts (Source of Truth):\n"
        f"<candidate_facts>{json.dumps(candidate_facts, ensure_ascii=False)}</candidate_facts>\n\n"
        "Target Job Analysis:\n"
        f"<job_analysis>{json.dumps(job_analysis, ensure_ascii=False)}</job_analysis>\n\n"
        "Prior ATS Analysis:\n"
        f"<ats_analysis>{json.dumps(ats_analysis, ensure_ascii=False)}</ats_analysis>\n\n"
        "Optimized Resume Representation to Review:\n"
        f"<optimized_resume>{json.dumps(optimized_resume, ensure_ascii=False)}</optimized_resume>"
    )
