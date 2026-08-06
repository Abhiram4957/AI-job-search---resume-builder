"""Deterministic candidate-profile extraction built on the existing PDF parser."""

from __future__ import annotations

import re
from dataclasses import dataclass
from pathlib import Path

from src.resume_parser import extract_text_from_pdf, is_section_heading


EMAIL_PATTERN = re.compile(r"\b[A-Z0-9._%+-]+@[A-Z0-9.-]+\.[A-Z]{2,}\b", re.IGNORECASE)
PHONE_PATTERN = re.compile(r"(?<!\d)(?:\+?\d[\d\s().-]{7,}\d)(?!\d)")
LINK_PATTERN = re.compile(
    r"(?:https?://)?(?:www\.)?(?:linkedin\.com/in/[^\s|,;]+|github\.com/[^\s|,;]+|[\w.-]+\.(?:dev|io|me|com)/[^\s|,;]+)",
    re.IGNORECASE,
)

SECTION_NAMES = {
    "education": {"EDUCATION", "ACADEMIC BACKGROUND", "QUALIFICATIONS"},
    "skills": {"SKILLS", "TECHNICAL SKILLS", "CORE SKILLS", "TECHNICAL EXPERTISE"},
    "experience": {
        "EXPERIENCE",
        "WORK EXPERIENCE",
        "PROFESSIONAL EXPERIENCE",
        "INTERNSHIPS",
        "INTERNSHIP EXPERIENCE",
        "EMPLOYMENT",
    },
    "projects": {"PROJECTS", "PERSONAL PROJECTS", "ACADEMIC PROJECTS"},
    "certifications": {"CERTIFICATIONS", "CERTIFICATES", "LICENSES"},
    "achievements": {
        "ACHIEVEMENTS",
        "ACTIVITIES",
        "ACHIEVEMENTS & ACTIVITIES",
        "AWARDS",
        "HONORS",
        "ACCOMPLISHMENTS",
    },
}


class ResumeParseError(ValueError):
    """Raised when an uploaded file cannot produce a usable PDF resume."""


@dataclass(frozen=True)
class ExtractedCandidateProfile:
    """Structured, deterministic information extracted from a resume PDF."""

    full_name: str
    email: str | None
    phone: str | None
    education: list[str]
    skills: list[str]
    experience: list[str]
    projects: list[str]
    certifications: list[str]
    achievements: list[str]
    links: list[str]
    raw_text: str


def _normalize_heading(value: str) -> str:
    return re.sub(r"\s+", " ", value.strip().rstrip(":")).upper()


def _section_key(line: str) -> str | None:
    normalized = _normalize_heading(line)
    for key, aliases in SECTION_NAMES.items():
        if normalized in aliases:
            return key
    return None


def _clean_line(value: str) -> str:
    return re.sub(r"\s+", " ", value.strip().lstrip("•*-– ")).strip()


def _unique(values: list[str]) -> list[str]:
    seen: set[str] = set()
    result: list[str] = []
    for value in values:
        cleaned = _clean_line(value)
        key = cleaned.casefold()
        if cleaned and key not in seen:
            seen.add(key)
            result.append(cleaned)
    return result


def _split_skills(lines: list[str]) -> list[str]:
    return _unique(
        token
        for line in lines
        for token in re.split(r"[,|•;]", line)
    )


def _find_name(lines: list[str]) -> str:
    for line in lines:
        candidate = _clean_line(line)
        if not candidate or EMAIL_PATTERN.search(candidate) or PHONE_PATTERN.search(candidate):
            continue
        if LINK_PATTERN.search(candidate) or _section_key(candidate) or is_section_heading(candidate):
            continue
        if len(candidate) <= 255:
            return candidate
    return "Unknown Candidate"


def _extract_links(raw_text: str) -> list[str]:
    links = []
    for match in LINK_PATTERN.findall(raw_text):
        link = match.rstrip(".,;:)")
        if not link.startswith(("http://", "https://")):
            link = f"https://{link}"
        links.append(link)
    return _unique(links)


def _extract_phone(raw_text: str) -> str | None:
    match = PHONE_PATTERN.search(raw_text)
    return _clean_line(match.group(0)) if match else None


def _partition_sections(raw_text: str) -> tuple[list[str], dict[str, list[str]]]:
    header_lines: list[str] = []
    sections = {key: [] for key in SECTION_NAMES}
    active_section: str | None = None

    for raw_line in raw_text.splitlines():
        line = _clean_line(raw_line)
        if not line:
            continue
        section = _section_key(line)
        if section:
            active_section = section
            continue
        if is_section_heading(line):
            active_section = None
            continue
        if active_section:
            sections[active_section].append(line)
        else:
            header_lines.append(line)
    return header_lines, sections


def extract_candidate_profile(pdf_path: str | Path) -> ExtractedCandidateProfile:
    """Extract a deterministic candidate profile using the existing PDF text reader."""
    try:
        raw_text = extract_text_from_pdf(str(pdf_path)).strip()
    except Exception as error:
        raise ResumeParseError("The uploaded file could not be read as a PDF resume.") from error

    if not raw_text:
        raise ResumeParseError("The uploaded PDF does not contain extractable text.")

    header_lines, sections = _partition_sections(raw_text)
    email_match = EMAIL_PATTERN.search(raw_text)
    return ExtractedCandidateProfile(
        full_name=_find_name(header_lines),
        email=email_match.group(0).lower() if email_match else None,
        phone=_extract_phone(raw_text),
        education=_unique(sections["education"]),
        skills=_split_skills(sections["skills"]),
        experience=_unique(sections["experience"]),
        projects=_unique(sections["projects"]),
        certifications=_unique(sections["certifications"]),
        achievements=_unique(sections["achievements"]),
        links=_extract_links(raw_text),
        raw_text=raw_text,
    )
