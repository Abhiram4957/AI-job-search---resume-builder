"""
AI Job Application Agent - Main Orchestrator
-------------------------------------------
Uses Groq API for high-speed LLM tasks.
Self-installs all dependencies on run.
"""

import sys
import subprocess
import os

# --- AUTO-DEPENDENCY INSTALLATION ---
def install_dependencies():
    required = {
        "groq": "groq",
        "pdfplumber": "pdfplumber",
        "python-docx": "docx",
        "pandas": "pandas",
        "openpyxl": "openpyxl",
        "python-dotenv": "dotenv",
        "requests": "requests",
        "beautifulsoup4": "bs4",
        "lxml": "lxml"
    }
    
    for pkg, import_name in required.items():
        try:
            __import__(import_name)
        except ImportError:
            print(f">>> Installing missing dependency: {pkg}...")
            subprocess.check_call([sys.executable, "-m", "pip", "install", pkg])

# Run the installer BEFORE any other imports
install_dependencies()

# --- NOW START THE MAIN IMPORTS ---
import re
import logging
import time
from pathlib import Path
from dotenv import load_dotenv
from groq import Groq

# Custom modules
from src.resume_parser import extract_text_from_pdf, analyze_resume_with_llm
from src.job_scraper import scrape_all_sites
from src.resume_tailor import tailor_resume_with_llm, save_resume_as_docx, generate_default_resume_text
from src.storage import log_application
import pandas as pd

# --- LOGGING SETUP ---
def setup_logging():
    log_dir = Path("logs")
    log_dir.mkdir(exist_ok=True)
    logging.basicConfig(
        level=logging.INFO,
        format="%(asctime)s [%(levelname)s] %(name)s - %(message)s",
        handlers=[
            logging.StreamHandler(),
            logging.FileHandler("logs/agent.log", mode="a", encoding="utf-8")
        ],
    )

setup_logging()
logger = logging.getLogger("main")

def find_resume_pdf(data_dir: str) -> str:
    data_path = Path(data_dir)
    pdfs = list(data_path.glob("*.pdf"))
    if not pdfs:
        raise FileNotFoundError(f"No PDF resume found in '{data_dir}'.")
    return str(pdfs[0])

def sanitize_filename(text: str, max_len: int = 40) -> str:
    clean = re.sub(r"[^\w\s-]", "", text).strip().replace(" ", "_")
    return clean[:max_len]

def main():
    logger.info("=" * 60)
    logger.info("  AI Job Application Agent (Groq) - Starting Up")
    logger.info("=" * 60)

    load_dotenv()
    api_key = os.getenv("GROQ_API_KEY")
    search_keywords_str = os.getenv("SEARCH_KEYWORDS", "software engineer")
    locations_str = os.getenv("LOCATION", "India")
    max_jobs_per_site = int(os.getenv("MAX_JOBS_PER_SITE", 10))
    excel_log_path = "data/applications.xlsx"

    # Split keywords and locations
    search_keywords = [k.strip() for k in search_keywords_str.split(",")]
    locations = [l.strip() for l in locations_str.split(",")]

    if not api_key:
        raise ValueError("GROQ_API_KEY not found in .env file.")

    # LLM Client (Groq)
    client = Groq(api_key=api_key)
    logger.info("Groq Client Initialized.")

    # 1. Parse Resume
    pdf_path = find_resume_pdf("data")
    raw_resume_text = extract_text_from_pdf(pdf_path)
    base_profile = analyze_resume_with_llm(raw_resume_text, client)
    time.sleep(2) # Stability delay

    # 2. Scrape Jobs (Multiple keywords & locations)
    all_jobs = []
    
    # Load existing jobs to avoid duplicates
    existing_urls = set()
    if os.path.exists(excel_log_path):
        try:
            df_existing = pd.read_excel(excel_log_path)
            if "Apply URL" in df_existing.columns:
                existing_urls = set(df_existing["Apply URL"].dropna().unique())
        except Exception as e:
            logger.warning(f"Could not load existing applications: {e}")

    for kw in search_keywords:
        for loc in locations:
            logger.info(f"Searching for '{kw}' in '{loc}'...")
            found_jobs = scrape_all_sites(kw, loc, max_jobs_per_site)
            for job in found_jobs:
                if job.get("apply_url") not in existing_urls:
                    all_jobs.append(job)
                    existing_urls.add(job.get("apply_url")) # Avoid same job twice in same run
                else:
                    logger.debug(f"Skipping existing job: {job['title']} @ {job['company']}")

    if not all_jobs:
        logger.warning("No jobs found matching your criteria.")
        return

    # 3. Process each job
    processed_count = 0
    total_to_process = len(all_jobs)
    for i, job in enumerate(all_jobs, start=1):
        logger.info(f"[{i}/{total_to_process}] Processing {job['title']} @ {job['company']}")
        
        safe_title = sanitize_filename(job.get("title", "role"))
        safe_company = sanitize_filename(job.get("company", "company"))
        resume_filename = f"{safe_company}_{safe_title}.docx"
        resume_output_path = str(Path("data/tailored_resumes") / resume_filename)

        try:
            tailored_text = tailor_resume_with_llm(base_profile, job, client)
            save_resume_as_docx(tailored_text, base_profile, job, resume_output_path)
            status = "Pending Manual Apply"
            processed_count += 1
            time.sleep(1) # Groq is very fast, but let's be safe
        except Exception as e:
            logger.error(f"Failed to tailor resume for {job['title']}: {e}")
            logger.info("Falling back to default resume structure...")
            try:
                default_text = generate_default_resume_text(base_profile)
                save_resume_as_docx(default_text, base_profile, job, resume_output_path)
                status = "Default Resume (Tailoring Failed)"
                processed_count += 1
            except Exception as e2:
                logger.error(f"Critical failure: could not even save default resume: {e2}")
                resume_output_path = "Failed"
                status = "Critical Failure"

        log_application(
            excel_path=excel_log_path,
            company=job.get("company", "N/A"),
            role=job.get("title", "N/A"),
            source_site=job.get("source", "N/A"),
            apply_url=job.get("apply_url", "N/A"),
            job_description_summary=job.get("description", "N/A"),
            tailored_resume_path=resume_output_path,
            status=status
        )

    logger.info("=" * 60)
    logger.info(f"DONE! Processed {processed_count} applications. Check data/applications.xlsx")
    logger.info("=" * 60)

if __name__ == "__main__":
    main()
