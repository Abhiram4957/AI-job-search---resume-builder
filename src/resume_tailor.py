"""
resume_tailor.py
----------------
Rewrites only the resume summary for a target job description and rebuilds
the output DOCX so it stays aligned to the original single-page resume.
"""

import logging
import os
import re
from difflib import SequenceMatcher

from docx import Document
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.shared import Pt

from src.llm_utils import call_llm

logger = logging.getLogger(__name__)


RESUME_TERM_ALIASES = {
    "Python": ("python",),
    "JavaScript": ("javascript",),
    "React.js": ("react.js", "react js", "react"),
    "HTML": ("html",),
    "CSS": ("css",),
    "Tailwind CSS": ("tailwind.css", "tailwind css", "tailwind"),
    "Bootstrap": ("bootstrap",),
    "MongoDB": ("mongodb",),
    "Express.js": ("express.js", "express js", "express"),
    "Node.js": ("node.js", "node js"),
    "REST APIs": ("rest apis", "rest api"),
    "MERN stack": ("mern stack", "mern"),
    "Machine Learning": ("machine learning",),
    "NLP": ("nlp",),
    "Prompt Engineering": ("prompt engineering",),
    "AI agents": ("ai agents", "ai agent"),
    "Text-to-Speech (TTS)": ("text-to-speech", "tts"),
}

ROLE_FOCUS_CONFIGS = {
    "frontend": {
        "triggers": ("frontend", "front-end", "react", "ui", "javascript"),
        "priority_terms": ("React.js", "JavaScript", "HTML", "CSS", "Tailwind CSS", "Bootstrap"),
    },
    "backend": {
        "triggers": ("backend", "back-end", "node", "api", "server", "express", "mongodb"),
        "priority_terms": ("Node.js", "Express.js", "MongoDB", "REST APIs", "Python", "MERN stack"),
    },
    "ai_ml": {
        "triggers": ("ai/ml", "ai ml", "machine learning", "ml", "artificial intelligence", "nlp", "prompt", "tts"),
        "priority_terms": ("Python", "Machine Learning", "NLP", "Prompt Engineering", "AI agents", "Text-to-Speech (TTS)"),
    },
    "full_stack": {
        "triggers": ("full stack", "full-stack", "mern", "software engineer", "software developer", "web"),
        "priority_terms": ("MERN stack", "React.js", "Node.js", "Express.js", "MongoDB", "REST APIs", "Python"),
    },
}

GENERIC_COMPANY_TOKENS = {
    "private",
    "limited",
    "ltd",
    "inc",
    "solutions",
    "solution",
    "technologies",
    "technology",
    "remote",
    "hyderabad",
    "telangana",
    "india",
    "pvt",
}


def _normalize_summary_text(text: str) -> str:
    cleaned_lines = []
    for raw_line in text.splitlines():
        line = raw_line.strip().strip('"').strip("'")
        if not line:
            continue
        line = re.sub(r"^(professional\s+summary|summary)\s*:?\s*", "", line, flags=re.IGNORECASE)
        line = re.sub(r"^[\-\*\u2022]+\s*", "", line)
        if line:
            cleaned_lines.append(line)
    return re.sub(r"\s+", " ", " ".join(cleaned_lines)).strip()


def _trim_to_limits(text: str, max_words: int, max_chars: int) -> str:
    trimmed = re.sub(r"\s+", " ", text).strip()

    if max_words > 0:
        words = trimmed.split()
        if len(words) > max_words:
            trimmed = " ".join(words[:max_words]).rstrip(",;:")

    if max_chars > 0 and len(trimmed) > max_chars:
        trimmed = trimmed[:max_chars].rstrip(" ,;:")

    if trimmed and trimmed[-1] not in ".!?":
        trimmed += "."
    return trimmed


def _sentence_count(text: str) -> int:
    normalized = (
        text.replace("React.js", "ReactJS")
        .replace("Node.js", "NodeJS")
        .replace("Express.js", "ExpressJS")
    )
    return len([part for part in re.split(r"[.!?]+\s*", normalized.strip()) if part])


def _clean_job_value(value) -> str:
    text = str(value or "").strip()
    if not text or text.lower() in {"n/a", "na", "nan", "none"}:
        return ""
    return re.sub(r"\s+", " ", text)


def _compact_text(text: str, max_words: int) -> str:
    text = re.sub(r"\s*\([^)]*\)", "", text).strip()
    words = text.split()
    if len(words) <= max_words:
        return text
    return " ".join(words[:max_words])


def _significant_tokens(text: str) -> list[str]:
    tokens = [
        token
        for token in re.findall(r"[A-Za-z]+", text.lower())
        if len(token) > 2 and token not in GENERIC_COMPANY_TOKENS
    ]
    return tokens


def _normalize_signature(text: str) -> str:
    return re.sub(r"[^a-z0-9]+", "", text.lower())


def _contains_any_alias(text: str, aliases: tuple[str, ...]) -> bool:
    lowered = text.lower()
    for alias in aliases:
        pattern = r"(?<![a-z0-9])" + re.escape(alias.lower()) + r"(?![a-z0-9])"
        if re.search(pattern, lowered):
            return True
    return False


def _detect_role_focus(job: dict) -> str:
    job_text = f"{job.get('title', '')} {job.get('description', '')}".lower()
    for focus_name, config in ROLE_FOCUS_CONFIGS.items():
        if any(trigger in job_text for trigger in config["triggers"]):
            return focus_name
    return "generic"


def _get_priority_terms(resume_profile: dict, job: dict) -> list[str]:
    resume_text = resume_profile.get("raw_text", "").lower()
    job_text = f"{job.get('title', '')} {job.get('description', '')}".lower()
    focus_name = _detect_role_focus(job)

    terms = []
    for term in ROLE_FOCUS_CONFIGS.get(focus_name, {}).get("priority_terms", ()):
        aliases = RESUME_TERM_ALIASES.get(term, ())
        if aliases and _contains_any_alias(resume_text, aliases) and _contains_any_alias(job_text, aliases):
            terms.append(term)

    if terms:
        return terms

    for term, aliases in RESUME_TERM_ALIASES.items():
        if _contains_any_alias(resume_text, aliases) and _contains_any_alias(job_text, aliases):
            terms.append(term)

    return terms[:6]


def _summary_mentions_terms(summary: str, terms: list[str]) -> bool:
    summary_text = summary.lower()
    for term in terms:
        aliases = RESUME_TERM_ALIASES.get(term, ())
        if aliases and _contains_any_alias(summary_text, aliases):
            return True
    return False


def _build_company_tailored_sentence(job: dict, focus_phrase: str) -> str:
    title = _compact_text(_clean_job_value(job.get("title")), 5)
    company = _compact_text(_clean_job_value(job.get("company")), 3)

    if title and company:
        return f"Prepared to contribute to {company}'s {title} role through {focus_phrase}."
    if title:
        return f"Prepared to contribute to {title} roles through {focus_phrase}."
    if company:
        return f"Prepared to contribute at {company} through {focus_phrase}."
    return f"Prepared to contribute through {focus_phrase}."


def _summary_mentions_company(summary: str, job: dict) -> bool:
    company = _clean_job_value(job.get("company"))
    if not company:
        return True

    company_tokens = _significant_tokens(company)
    if not company_tokens:
        return True

    summary_text = summary.lower()
    return any(token in summary_text for token in company_tokens[:2])


def _build_rule_based_summary(resume_profile: dict, job: dict) -> str:
    focus_name = _detect_role_focus(job)
    priority_terms = _get_priority_terms(resume_profile, job)

    if focus_name == "frontend":
        summary = (
            "Full Stack Developer with hands-on experience building React.js interfaces using "
            "JavaScript, HTML, CSS, Tailwind CSS, and Bootstrap. "
            + _build_company_tailored_sentence(
                job,
                "reusable UI and MERN project experience",
            )
        )
    elif focus_name == "backend":
        summary = (
            "Full Stack Developer with hands-on experience building MERN stack applications using "
            "Node.js, Express.js, MongoDB, and REST APIs. "
            + _build_company_tailored_sentence(
                job,
                "backend API and web application experience",
            )
        )
    elif focus_name == "ai_ml":
        summary = (
            "AI/ML engineer and Full Stack Developer with hands-on experience in Python, Machine "
            "Learning, NLP, Prompt Engineering, and AI agents. "
            + _build_company_tailored_sentence(
                job,
                "applied ML, TTS, and AI project experience",
            )
        )
    elif focus_name == "full_stack":
        summary = (
            "Full Stack Developer with hands-on experience in MERN stack development using React.js, "
            "Node.js, Express.js, MongoDB, and REST APIs. "
            + _build_company_tailored_sentence(
                job,
                "full-stack web application and API experience",
            )
        )
    else:
        summary = (
            "Full Stack Developer and AI/ML engineer with hands-on experience in Python, JavaScript, "
            "MERN stack development, and REST APIs. "
            + _build_company_tailored_sentence(
                job,
                "web application and AI-driven project experience",
            )
        )

    if priority_terms and not _summary_mentions_terms(summary, priority_terms[:2]):
        term_text = ", ".join(priority_terms[:4])
        summary = (
            f"Full Stack Developer and AI/ML engineer with hands-on experience in {term_text}. "
            + _build_company_tailored_sentence(
                job,
                "resume-backed internship and API experience",
            )
        )

    return summary


def _summary_is_too_similar(summary: str, original_summary: str) -> bool:
    normalized_summary = _normalize_signature(summary)
    normalized_original = _normalize_signature(original_summary)
    if not normalized_summary:
        return True
    if normalized_summary == normalized_original:
        return True
    similarity = SequenceMatcher(None, normalized_summary, normalized_original).ratio()
    return similarity >= 0.88


def _wrap_text_like_template(text: str, template_lines: list[dict]) -> list[str]:
    words = text.split()
    if not words:
        return []

    widths = [max(len(line.get("text", "").strip()), 20) for line in template_lines if line.get("text", "").strip()]
    if not widths:
        return [text]

    wrapped_lines = []
    remaining_words = words[:]

    for width in widths[:-1]:
        if not remaining_words:
            break

        current_words = []
        while remaining_words:
            candidate_words = current_words + [remaining_words[0]]
            candidate_text = " ".join(candidate_words)
            if len(candidate_text) <= width or not current_words:
                current_words.append(remaining_words.pop(0))
            else:
                break

        wrapped_lines.append(" ".join(current_words))

    if remaining_words:
        wrapped_lines.append(" ".join(remaining_words))

    return wrapped_lines


def tailor_summary_with_llm(resume_profile: dict, job: dict, model) -> str:
    """
    Rewrites only the summary while keeping all other resume content unchanged.
    """
    logger.info(f"Tailoring summary for: {job['title']} @ {job['company']}")

    original_summary = resume_profile.get("summary", "").strip()
    if not original_summary:
        logger.info("No summary section found in the input resume. Keeping resume unchanged.")
        return ""

    max_words = max(len(original_summary.split()), 36)
    min_words = max(26, min(max_words - 4, int(round(max_words * 0.75))))
    max_chars = max(len(original_summary), 320)
    role_focus = _detect_role_focus(job)
    priority_terms = _get_priority_terms(resume_profile, job)
    emphasis_line = ", ".join(priority_terms[:5]) if priority_terms else "No exact overlap keywords found; use the job title as the main tailoring signal."
    target_title = _clean_job_value(job.get("title")) or "target role"
    target_company = _clean_job_value(job.get("company"))

    prompt = f"""
You are tailoring ONLY the summary section of a resume.

The rest of the resume will remain unchanged outside this task.
Do not add new facts, skills, tools, employers, projects, or achievements that are not supported by the resume.
The output resume must stay single-page, so the new summary must stay concise.
The rewritten summary must be meaningfully different in wording from the original summary.

ORIGINAL SUMMARY:
{original_summary}

RESUME FACTS:
{resume_profile.get('raw_text', '')}

JOB DETAILS:
Title: {job['title']}
Company: {job['company']}
Description: {job['description'][:2000]}

RULES:
1. Rewrite only the summary.
2. Keep it fully truthful to the resume.
3. Write exactly 2 sentences.
4. Keep it concise, ATS-friendly, and between {min_words} and {max_words} words total.
5. The first sentence should focus on resume-backed strengths relevant to the role.
6. The second sentence should tailor the summary to the {target_title} opportunity{f' at {target_company}' if target_company else ''}.
7. Prioritize this role focus when truthful: {role_focus}.
8. Emphasize these resume-backed terms when relevant: {emphasis_line}
9. Mention the target company once if it is available.
10. Return plain text only with no heading, bullets, or quotes.
"""

    try:
        summary = _normalize_summary_text(call_llm(model, prompt))
        if len(summary.split()) > max_words or len(summary) > max_chars:
            shorten_prompt = f"""
Rewrite the following resume summary so it stays between {min_words} and {max_words} words, within {max_chars} characters, and exactly 2 sentences.
Keep the company mention if available. Return plain text only.

SUMMARY:
{summary}
"""
            summary = _normalize_summary_text(call_llm(model, shorten_prompt))

        if (
            len(summary.split()) < min_words
            or _sentence_count(summary) < 2
            or _summary_is_too_similar(summary, original_summary)
        ):
            retry_prompt = f"""
Rewrite the resume summary again so it is clearly different from the original wording while staying fully truthful.
Use the target role title as a stronger signal.
If relevant, emphasize: {emphasis_line}
Write exactly 2 sentences and keep it between {min_words} and {max_words} words and within {max_chars} characters.
Mention the target company once if it is available.
Return plain text only.

ORIGINAL SUMMARY:
{original_summary}

TARGET ROLE:
{job['title']} @ {job['company']}

JOB DESCRIPTION:
{job['description'][:2000]}
"""
            summary = _normalize_summary_text(call_llm(model, retry_prompt))

        if (
            len(summary.split()) < min_words
            or _sentence_count(summary) < 2
            or _summary_is_too_similar(summary, original_summary)
        ):
            summary = _build_rule_based_summary(resume_profile, job)

        if priority_terms and not _summary_mentions_terms(summary, priority_terms[:2]):
            summary = _build_rule_based_summary(resume_profile, job)

        if not _summary_mentions_company(summary, job):
            summary = _build_rule_based_summary(resume_profile, job)

        summary = _trim_to_limits(summary, max_words=max_words, max_chars=max_chars)
        logger.info("Groq returned a tailored summary.")
        logger.info("Final summary preview: %s", summary[:180])
        return summary or original_summary
    except Exception as e:
        logger.error(f"Groq API error during summary tailoring: {e}")
        raise


def tailor_resume_with_llm(base_profile: dict, job: dict, model) -> str:
    """
    Backward-compatible wrapper that now returns only the tailored summary.
    """
    return tailor_summary_with_llm(base_profile, job, model)


def _apply_page_layout(doc: Document, layout: dict):
    section = doc.sections[0]
    section.page_width = Pt(layout["page_width_pt"])
    section.page_height = Pt(layout["page_height_pt"])
    section.left_margin = Pt(layout["left_margin_pt"])
    section.right_margin = Pt(layout["right_margin_pt"])
    section.top_margin = Pt(layout["top_margin_pt"])
    section.bottom_margin = Pt(layout["bottom_margin_pt"])


def _configure_normal_style(doc: Document, layout: dict):
    style = doc.styles["Normal"]
    style.font.name = "Calibri"
    style.font.size = Pt(10.0)


def _add_clean_paragraph(
    doc: Document,
    text: str,
    *,
    alignment=WD_ALIGN_PARAGRAPH.LEFT,
    left_indent_pt: float = 0.0,
    font_size_pt: float = 10.0,
    bold: bool = False,
    space_before_pt: float = 0.0,
):
    paragraph = doc.add_paragraph()
    paragraph.alignment = alignment
    paragraph.paragraph_format.space_before = Pt(space_before_pt)
    paragraph.paragraph_format.space_after = Pt(0)
    paragraph.paragraph_format.line_spacing = 1.0
    if alignment == WD_ALIGN_PARAGRAPH.LEFT and left_indent_pt > 0:
        paragraph.paragraph_format.left_indent = Pt(left_indent_pt)

    run = paragraph.add_run(text)
    run.font.name = "Calibri"
    run.font.size = Pt(font_size_pt)
    run.bold = bold
    return paragraph


def _add_fragment_paragraph(
    doc: Document,
    line: dict,
    layout: dict,
    *,
    bold: bool = False,
    font_size_pt: float = 10.0,
    space_before_pt: float = 0.0,
):
    paragraph = doc.add_paragraph()
    paragraph.alignment = WD_ALIGN_PARAGRAPH.LEFT
    paragraph.paragraph_format.space_before = Pt(space_before_pt)
    paragraph.paragraph_format.space_after = Pt(0)
    paragraph.paragraph_format.line_spacing = 1.0
    left_indent_pt = max(line["x0"] - layout["left_margin_pt"], 0)
    if left_indent_pt > 0:
        paragraph.paragraph_format.left_indent = Pt(left_indent_pt)

    fragments = line.get("fragments") or [{"text": line["text"], "x0": line["x0"]}]
    for fragment in fragments[1:]:
        tab_stop_position = max(fragment["x0"] - layout["left_margin_pt"], 0)
        paragraph.paragraph_format.tab_stops.add_tab_stop(Pt(tab_stop_position))

    for index, fragment in enumerate(fragments):
        if index:
            paragraph.add_run("\t")
        run = paragraph.add_run(fragment["text"])
        run.font.name = "Calibri"
        run.font.size = Pt(font_size_pt)
        run.bold = bold

    return paragraph


def _is_indented(line: dict, layout: dict, threshold: float = 8.0) -> bool:
    return (line["x0"] - layout["left_margin_pt"]) > threshold


def _merge_detail_lines(lines: list[dict]) -> list[str]:
    merged = []
    buffer = []

    for index, line in enumerate(lines):
        text = line["text"].strip()
        if not text:
            continue

        buffer.append(text)
        next_line = lines[index + 1] if index + 1 < len(lines) else None
        if not next_line:
            merged.append(" ".join(buffer))
            buffer = []
            continue

        same_indent = abs(next_line["x0"] - line["x0"]) <= 2.0
        next_text = next_line["text"].strip()
        should_continue = (
            same_indent
            and not text.endswith((".", "!", "?", ":"))
            and (next_text[:1].islower() or len(text) >= 60)
        )

        if not should_continue:
            merged.append(" ".join(buffer))
            buffer = []

    return merged


def _merge_activity_lines(lines: list[dict]) -> list[str]:
    merged = []
    buffer = []

    for index, line in enumerate(lines):
        text = line["text"].strip()
        if not text:
            continue

        buffer.append(text)
        next_line = lines[index + 1] if index + 1 < len(lines) else None
        if not next_line:
            merged.append(" ".join(buffer))
            buffer = []
            continue

        next_text = next_line["text"].strip()
        if not next_text[:1].islower():
            merged.append(" ".join(buffer))
            buffer = []

    return merged


def _add_section_heading(doc: Document, heading_text: str):
    _add_clean_paragraph(
        doc,
        heading_text,
        alignment=WD_ALIGN_PARAGRAPH.LEFT,
        font_size_pt=11.0,
        bold=True,
        space_before_pt=4.0,
    )


def _render_simple_section(doc: Document, lines: list[dict], layout: dict):
    for line in lines:
        _add_clean_paragraph(
            doc,
            line["text"],
            left_indent_pt=max(line["x0"] - layout["left_margin_pt"], 0),
            font_size_pt=10.0,
            bold=line.get("bold", False),
        )


def _render_activity_section(doc: Document, lines: list[dict], layout: dict):
    for text in _merge_activity_lines(lines):
        _add_clean_paragraph(
            doc,
            text,
            left_indent_pt=0,
            font_size_pt=10.0,
        )


def _render_grouped_section(
    doc: Document,
    lines: list[dict],
    layout: dict,
    *,
    header_bold: bool = True,
):
    index = 0
    while index < len(lines):
        line = lines[index]
        if _is_indented(line, layout):
            _add_clean_paragraph(
                doc,
                line["text"],
                left_indent_pt=max(line["x0"] - layout["left_margin_pt"], 0),
                font_size_pt=10.0,
            )
            index += 1
            continue

        _add_fragment_paragraph(
            doc,
            line,
            layout,
            bold=header_bold or line.get("bold", False),
            font_size_pt=10.0,
        )
        index += 1

        detail_lines = []
        while index < len(lines) and _is_indented(lines[index], layout):
            detail_lines.append(lines[index])
            index += 1

        if detail_lines:
            detail_indent = max(detail_lines[0]["x0"] - layout["left_margin_pt"], 0)
            for merged_text in _merge_detail_lines(detail_lines):
                _add_clean_paragraph(
                    doc,
                    merged_text,
                    left_indent_pt=detail_indent,
                    font_size_pt=10.0,
                )


def save_resume_as_docx(
    resume_profile: dict,
    tailored_summary: str,
    output_path: str,
):
    """
    Rebuilds the DOCX from the parsed PDF template so the generated resume keeps
    the original section order, skills layout, and one-page structure.
    """
    logger.info(f"Generating DOCX: {output_path}")

    doc = Document()
    layout = resume_profile["layout"]
    _apply_page_layout(doc, layout)
    _configure_normal_style(doc, layout)

    _add_clean_paragraph(
        doc,
        resume_profile["name_line"]["text"],
        alignment=WD_ALIGN_PARAGRAPH.CENTER,
        font_size_pt=18.0,
        bold=True,
    )
    for contact_line in resume_profile.get("contact_lines", []):
        _add_clean_paragraph(
            doc,
            contact_line["text"],
            alignment=WD_ALIGN_PARAGRAPH.CENTER,
            font_size_pt=9.5,
        )

    summary_heading = resume_profile.get("summary_heading")

    for section in resume_profile.get("sections", []):
        _add_section_heading(doc, section["heading_text"])

        if section["heading"] == summary_heading:
            summary_text = tailored_summary or resume_profile.get("summary", "")
            _add_clean_paragraph(
                doc,
                summary_text,
                left_indent_pt=0,
                font_size_pt=10.0,
            )
            continue

        if section["heading"] == "INTERNSHIPS":
            _render_grouped_section(doc, section["content_lines"], layout, header_bold=True)
            continue

        if section["heading"] == "PROJECTS":
            _render_grouped_section(doc, section["content_lines"], layout, header_bold=True)
            continue

        if section["heading"] == "ACTIVITIES":
            _render_activity_section(doc, section["content_lines"], layout)
            continue

        _render_simple_section(doc, section["content_lines"], layout)

    os.makedirs(os.path.dirname(output_path), exist_ok=True)
    doc.save(output_path)
    logger.info(f"DOCX saved: {output_path}")
