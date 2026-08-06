"""
resume_parser.py
----------------
Reads your base PDF resume, extracts raw text, and uses Groq
to structure your profile (skills, experience, education, etc.).
"""

import logging
import re
from collections import Counter

import pdfplumber
from src.llm_utils import call_llm

logger = logging.getLogger(__name__)


SECTION_HEADING_PATTERN = re.compile(r"^[A-Z][A-Z\s/&-]{1,40}$")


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


def _clean_font_name(font_name: str) -> str:
    return font_name.split("+", 1)[-1] if "+" in font_name else font_name


def _font_family(font_name: str) -> str:
    cleaned = _clean_font_name(font_name)
    return cleaned.rsplit("-", 1)[0] if "-" in cleaned else cleaned


def _font_is_bold(font_name: str) -> bool:
    lowered = _clean_font_name(font_name).lower()
    return any(token in lowered for token in ("bold", "semibold", "black", "heavy"))


def _normalize_heading(text: str) -> str:
    return re.sub(r"\s+", " ", text.strip().rstrip(":")).upper()


def is_section_heading(text: str) -> bool:
    stripped = text.strip().rstrip(":")
    if any(char.islower() for char in stripped if char.isalpha()):
        return False

    candidate = _normalize_heading(text)
    if not candidate:
        return False
    if not SECTION_HEADING_PATTERN.match(candidate):
        return False
    if any(char.isdigit() for char in candidate):
        return False
    if any(token in text for token in ("|", "@", ".", "\u2022")):
        return False
    return True


def _build_fragments(words: list[dict], gap_threshold: float = 24.0) -> list[dict]:
    if not words:
        return []

    fragments = []
    current_fragment = [words[0]]

    for word in words[1:]:
        previous_word = current_fragment[-1]
        gap = float(word["x0"]) - float(previous_word["x1"])
        if gap > gap_threshold:
            fragments.append(current_fragment)
            current_fragment = [word]
        else:
            current_fragment.append(word)

    fragments.append(current_fragment)

    return [
        {
            "text": " ".join(fragment_word["text"] for fragment_word in fragment).strip(),
            "x0": min(float(fragment_word["x0"]) for fragment_word in fragment),
        }
        for fragment in fragments
    ]


def extract_pdf_lines(pdf_path: str) -> tuple[list[dict], dict]:
    """
    Extracts the first page of the PDF as line-level records with positioning
    and font metadata so the generated DOCX can mirror the original layout.
    """
    logger.info(f"Extracting resume layout from PDF: {pdf_path}")

    with pdfplumber.open(pdf_path) as pdf:
        if len(pdf.pages) != 1:
            raise ValueError(
                "Input resume must already be a single-page PDF so the tailored resume can remain strictly one page."
            )

        page = pdf.pages[0]
        words = page.extract_words(
            use_text_flow=True,
            keep_blank_chars=False,
            extra_attrs=["size", "fontname"],
        )

        if not words:
            raise ValueError(f"No readable text found in PDF: {pdf_path}")

        sorted_words = sorted(words, key=lambda word: (float(word["top"]), float(word["x0"])))
        line_groups = []
        line_tolerance = 1.5

        for word in sorted_words:
            word_top = float(word["top"])
            if not line_groups or abs(word_top - line_groups[-1]["top"]) > line_tolerance:
                line_groups.append({"top": word_top, "words": [word]})
            else:
                line_groups[-1]["words"].append(word)

        lines = []
        for group in line_groups:
            group_words = sorted(group["words"], key=lambda word: float(word["x0"]))
            text = " ".join(word["text"] for word in group_words).strip()
            if not text:
                continue

            font_families = [_font_family(word["fontname"]) for word in group_words]
            line_fonts = [_clean_font_name(word["fontname"]) for word in group_words]
            lines.append(
                {
                    "text": text,
                    "top": min(float(word["top"]) for word in group_words),
                    "bottom": max(float(word["bottom"]) for word in group_words),
                    "x0": min(float(word["x0"]) for word in group_words),
                    "x1": max(float(word["x1"]) for word in group_words),
                    "font_size_pt": round(
                        sum(float(word["size"]) for word in group_words) / len(group_words),
                        1,
                    ),
                    "font_name": Counter(font_families).most_common(1)[0][0] or "Calibri",
                    "bold": sum(1 for font_name in line_fonts if _font_is_bold(font_name)) >= max(
                        1, len(line_fonts) / 2
                    ),
                    "fragments": _build_fragments(group_words),
                }
            )

        layout = {
            "page_width_pt": float(page.width),
            "page_height_pt": float(page.height),
            "left_margin_pt": min(line["x0"] for line in lines),
            "right_margin_pt": max(float(page.width) - max(line["x1"] for line in lines), 12.0),
            "top_margin_pt": max(min(line["top"] for line in lines), 12.0),
            "bottom_margin_pt": max(float(page.height) - max(line["bottom"] for line in lines), 12.0),
        }

        logger.info(f"Captured {len(lines)} layout lines from the input resume.")
        return lines, layout


def parse_resume_pdf(pdf_path: str) -> dict:
    """
    Parses the resume directly from the source PDF so section order, line
    structure, and layout cues match the original resume template.
    """
    lines, layout = extract_pdf_lines(pdf_path)

    if not lines:
        raise ValueError("Could not parse any lines from the input resume PDF.")

    name_line = lines[0]
    contact_lines = []
    sections = []
    current_section = None

    for line in lines[1:]:
        if is_section_heading(line["text"]):
            current_section = {
                "heading": _normalize_heading(line["text"]),
                "heading_text": line["text"].strip().rstrip(":"),
                "heading_line": line,
                "content_lines": [],
            }
            sections.append(current_section)
            continue

        if current_section is None:
            contact_lines.append(line)
            continue

        current_section["content_lines"].append(line)

    if not sections:
        raise ValueError("Could not identify resume sections from the input PDF.")

    summary_section = next(
        (section for section in sections if "SUMMARY" in section["heading"]),
        None,
    )
    summary_text = (
        " ".join(line["text"] for line in summary_section["content_lines"]).strip()
        if summary_section
        else ""
    )

    body_lines = [
        line
        for section in sections
        for line in section["content_lines"]
        if line["text"].strip()
    ]
    layout["body_font_name"] = body_lines[0]["font_name"] if body_lines else "Calibri"
    layout["body_font_size_pt"] = body_lines[0]["font_size_pt"] if body_lines else 10.0

    resume_profile = {
        "name": name_line["text"],
        "name_line": name_line,
        "contact_lines": contact_lines,
        "sections": sections,
        "summary_heading": summary_section["heading"] if summary_section else None,
        "summary": summary_text,
        "layout": layout,
        "raw_text": "\n".join(line["text"] for line in lines),
    }

    logger.info(
        "Resume parsed from PDF with sections: %s",
        [section["heading_text"] for section in sections],
    )
    return resume_profile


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
