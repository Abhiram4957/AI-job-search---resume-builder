"""
storage.py
----------
Manages logging of every job application attempt to an Excel file.
Each row captures: company, role, job description, resume path, apply URL, status, source site.
"""

import logging
import os
from datetime import datetime

import pandas as pd

logger = logging.getLogger(__name__)

# Column headers for the Excel tracking sheet
COLUMNS = [
    "Timestamp",
    "Company",
    "Role",
    "Source Site",
    "Apply URL",
    "Job Description (Summary)",
    "Tailored Resume Path",
    "Status",
]


def init_excel(excel_path: str) -> pd.DataFrame:
    """
    Loads existing Excel log if it exists, otherwise creates a fresh DataFrame.
    Returns the DataFrame so new rows can be appended.
    """
    if os.path.exists(excel_path):
        logger.info(f"Loading existing application log: {excel_path}")
        df = pd.read_excel(excel_path)
    else:
        logger.info(f"Creating new application log: {excel_path}")
        df = pd.DataFrame(columns=COLUMNS)
    return df


def log_application(
    excel_path: str,
    company: str,
    role: str,
    source_site: str,
    apply_url: str,
    job_description_summary: str,
    tailored_resume_path: str,
    status: str = "Pending Manual Apply",
):
    """
    Appends a new row to the Excel log for one job application.
    Creates the file if it doesn't exist yet.
    """
    df = init_excel(excel_path)

    new_row = {
        "Timestamp": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
        "Company": company,
        "Role": role,
        "Source Site": source_site,
        "Apply URL": apply_url,
        "Job Description (Summary)": job_description_summary[:500],  # Cap at 500 chars to keep Excel tidy
        "Tailored Resume Path": tailored_resume_path,
        "Status": status,
    }

    df = pd.concat([df, pd.DataFrame([new_row])], ignore_index=True)

    try:
        df.to_excel(excel_path, index=False)
        logger.info(f"Logged application: {role} @ {company} → {excel_path}")
    except Exception as e:
        logger.error(f"Failed to save Excel log: {e}")
        raise
