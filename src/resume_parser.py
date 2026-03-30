"""
resume_parser.py
----------------
Reads your base PDF resume, extracts raw text, and uses Groq
to structure your profile (skills, experience, education, etc.).
"""

import logging
import pdfplumber
from src.llm_utils import call_llm

logger = logging.getLogger(__name__)


def extract_text_from_pdf(pdf_path: str) -> str:
    """
    Opens a PDF file and pulls out all the text from every page.
    Returns a single string with the full resume text.
    """
    logger.info(f"Reading PDF: {pdf_path}")
    full_text = ""
    try:
        with pdfplumber.open(pdf_path) as pdf:
            for i, page in enumerate(pdf.pages):
                page_text = page.extract_text()
                if page_text:
                    full_text += page_text + "\n"
                logger.debug(f"  Page {i+1}: extracted {len(page_text or '')} characters")
    except Exception as e:
        logger.error(f"Failed to read PDF: {e}")
        raise
    logger.info(f"Total extracted text: {len(full_text)} characters")
    return full_text


def analyze_resume_with_llm(raw_text: str, model) -> dict:
    """
    Sends the raw resume text to Groq and asks it to return a
    structured summary of the candidate's profile as plain text sections.
    Returns a dict with keys: name, contact, summary, skills, experience, education, keywords.
    """
    logger.info("Sending resume to Groq for structured analysis...")

    prompt = f"""
You are a professional resume analyzer. Read the resume text below and extract the following information.
Return ONLY the structured data in the exact format shown — no extra commentary.

FORMAT:
NAME: <full name>
CONTACT: <email | phone | linkedin | github>
SUMMARY: <2-3 sentence professional summary>
SKILLS: <comma-separated list of all technical and soft skills>
EXPERIENCE: <list each job as: Job Title @ Company (Duration) - key achievements, one per bullet>
EDUCATION: <degree, institution, year>
PROJECTS: <list each project as: Project Name - brief description and key technologies used>
CERTIFICATIONS: <list certifications, one per line>
ACTIVITIES: <list extracurricular activities or awards, one per line>
KEYWORDS: <10-15 important keywords that describe this candidate's profile>

RESUME TEXT:
{raw_text}
"""

    try:
        structured_text = call_llm(model, prompt)
        logger.info("Groq analysis complete.")
        logger.debug(f"Structured profile:\n{structured_text}")
    except Exception as e:
        logger.error(f"Groq API call failed: {e}")
        raise

    # Parse the structured text into a Python dict for easy access later
    profile = {}
    key_map = {
        "NAME": "name",
        "CONTACT": "contact",
        "SUMMARY": "summary",
        "SKILLS": "skills",
        "EXPERIENCE": "experience",
        "EDUCATION": "education",
        "PROJECTS": "projects",
        "CERTIFICATIONS": "certifications",
        "ACTIVITIES": "activities",
        "KEYWORDS": "keywords",
    }
    current_key = None
    current_lines = []

    for line in structured_text.splitlines():
        # Check if this line starts a new section
        matched = False
        for prefix, dict_key in key_map.items():
            if line.startswith(f"{prefix}:"):
                # Save the previous section
                if current_key:
                    profile[current_key] = "\n".join(current_lines).strip()
                current_key = dict_key
                # Value may be on the same line after the colon
                value_after_colon = line[len(prefix) + 1:].strip()
                current_lines = [value_after_colon] if value_after_colon else []
                matched = True
                break
        if not matched and current_key:
            current_lines.append(line)

    # Save the last section
    if current_key:
        profile[current_key] = "\n".join(current_lines).strip()

    logger.info(f"Profile sections extracted: {list(profile.keys())}")
    return profile
