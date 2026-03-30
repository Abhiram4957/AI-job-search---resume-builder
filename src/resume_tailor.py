"""
resume_tailor.py
----------------
Uses Groq LLM to tailor your base resume profile to match a specific job description.
Outputs a formatted .docx resume file for that particular job.
"""

import logging
import os
from src.llm_utils import call_llm
from docx import Document
from docx.shared import Pt, RGBColor
from docx.enum.text import WD_ALIGN_PARAGRAPH

logger = logging.getLogger(__name__)


def tailor_resume_with_llm(base_profile: dict, job: dict, model) -> str:
    """
    Prompts Groq to rewrite the resume content to best match the job.
    Returns the tailored resume as a plain-text string (structured with sections).
    """
    logger.info(f"Tailoring resume for: {job['title']} @ {job['company']}")

    prompt = f"""
You are an expert resume writer. Your task is to tailor a candidate's resume to perfectly match a specific job description.

CANDIDATE PROFILE:
Name: {base_profile.get('name', 'N/A')}
Contact: {base_profile.get('contact', 'N/A')}
Summary: {base_profile.get('summary', 'N/A')}
Skills: {base_profile.get('skills', 'N/A')}
Experience: {base_profile.get('experience', 'N/A')}
Education: {base_profile.get('education', 'N/A')}
Projects: {base_profile.get('projects', 'N/A')}
Certifications: {base_profile.get('certifications', 'N/A')}
Activities: {base_profile.get('activities', 'N/A')}
Keywords: {base_profile.get('keywords', 'N/A')}

JOB DETAILS:
Title: {job['title']}
Company: {job['company']}
Description: {job['description'][:2000]}

INSTRUCTIONS:
1. Rewrite the Professional Summary to directly align with the job requirements.
2. Highlight only the most relevant skills for this role.
3. Reframe experience bullet points to emphasize achievements that match the job.
4. Include all other sections (Education, Projects, Certifications, Activities) from the candidate profile.
5. Projects should be tailored if they are relevant to the job, otherwise include them as-is.
6. Keep the resume concise and professional.
7. Return ONLY the resume content in the following format.

FORMAT:
PROFESSIONAL SUMMARY:
<tailored 2-3 sentence summary>

SKILLS:
<comma-separated relevant skills>

EXPERIENCE:
<Job Title @ Company (Duration)>
• <tailored achievement 1>
• <tailored achievement 2>

PROJECTS:
<Project Name>
• <tailored description/achievement 1>

EDUCATION:
<degree, institution, year>

CERTIFICATIONS:
<certification 1>

ACTIVITIES:
<activity 1>
"""

    try:
        tailored_text = call_llm(model, prompt)
        logger.info("Groq returned tailored resume content.")
        logger.debug(f"Tailored content preview:\n{tailored_text[:300]}...")
        return tailored_text
    except Exception as e:
        logger.error(f"Groq API error during tailoring: {e}")
        raise


def generate_default_resume_text(base_profile: dict) -> str:
    """
    Formats the base profile into a structured text string that 
    save_resume_as_docx can parse. Used as a fallback when LLM tailoring fails.
    """
    sections = []
    
    if base_profile.get("summary"):
        sections.append(f"PROFESSIONAL SUMMARY:\n{base_profile['summary']}")
    
    if base_profile.get("skills"):
        sections.append(f"SKILLS:\n{base_profile['skills']}")
        
    if base_profile.get("experience"):
        sections.append(f"EXPERIENCE:\n{base_profile['experience']}")
        
    if base_profile.get("projects"):
        sections.append(f"PROJECTS:\n{base_profile['projects']}")
        
    if base_profile.get("education"):
        sections.append(f"EDUCATION:\n{base_profile['education']}")

    if base_profile.get("certifications"):
        sections.append(f"CERTIFICATIONS:\n{base_profile['certifications']}")

    if base_profile.get("activities"):
        sections.append(f"ACTIVITIES:\n{base_profile['activities']}")

    return "\n\n".join(sections)


def save_resume_as_docx(
    tailored_text: str,
    base_profile: dict,
    job: dict,
    output_path: str,
):
    """
    Creates a professionally formatted .docx resume from the tailored text.
    Uses python-docx to apply heading styles, bold, and bullet points.
    """
    logger.info(f"Generating DOCX: {output_path}")
    doc = Document()

    # -- Helper to set default font throughout --
    style = doc.styles["Normal"]
    style.font.name = "Calibri"
    style.font.size = Pt(11)

    # -- Name as main heading --
    name = base_profile.get("name", "Candidate")
    heading = doc.add_heading(name, level=0)
    heading.alignment = WD_ALIGN_PARAGRAPH.CENTER
    heading.runs[0].font.color.rgb = RGBColor(0x1F, 0x39, 0x7A)  # Dark blue

    # -- Contact line --
    contact = base_profile.get("contact", "")
    if contact:
        contact_para = doc.add_paragraph(contact)
        contact_para.alignment = WD_ALIGN_PARAGRAPH.CENTER
        contact_para.runs[0].font.size = Pt(10)

    doc.add_paragraph()  # Spacer

    # -- Parse sections from tailored text and add them to the doc --
    sections = [
        "PROFESSIONAL SUMMARY",
        "SKILLS",
        "EXPERIENCE",
        "PROJECTS",
        "EDUCATION",
        "CERTIFICATIONS",
        "ACTIVITIES",
    ]

    lines = tailored_text.splitlines()
    current_section = None
    section_content = []

    def flush_section(section_name: str, content: list[str]):
        """Writes a collected section to the document."""
        if not section_name or not content:
            return

        # Section heading
        sec_heading = doc.add_heading(section_name.title(), level=2)
        sec_heading.runs[0].font.color.rgb = RGBColor(0x1F, 0x39, 0x7A)

        for line in content:
            line = line.strip()
            if not line:
                continue
            if line.startswith("•") or line.startswith("-"):
                # Bullet point
                p = doc.add_paragraph(line.lstrip("•-").strip(), style="List Bullet")
                p.runs[0].font.size = Pt(11)
            else:
                p = doc.add_paragraph(line)
                p.runs[0].font.size = Pt(11)

    for line in lines:
        # Detect section header (e.g. "PROFESSIONAL SUMMARY:")
        matched_section = None
        for sec in sections:
            if line.strip().upper().startswith(sec):
                matched_section = sec
                break

        if matched_section:
            flush_section(current_section, section_content)
            current_section = matched_section
            section_content = []
        else:
            section_content.append(line)

    # Flush the last section
    flush_section(current_section, section_content)

    # -- Footer note --
    doc.add_paragraph()
    footer_note = doc.add_paragraph(f"Tailored for: {job['title']} at {job['company']}")
    footer_note.runs[0].font.size = Pt(9)
    footer_note.runs[0].font.color.rgb = RGBColor(0x88, 0x88, 0x88)
    footer_note.alignment = WD_ALIGN_PARAGRAPH.RIGHT

    # Ensure output directory exists
    os.makedirs(os.path.dirname(output_path), exist_ok=True)
    doc.save(output_path)
    logger.info(f"DOCX saved: {output_path}")
