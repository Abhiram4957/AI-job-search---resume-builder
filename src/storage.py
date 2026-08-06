"""
storage.py
----------
Manages logging discovered jobs to an Excel file.
Each row captures: company, role, location, job description, apply URL,
status, and source site.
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
    "Location",
    "Source Site",
    "Apply URL",
    "Job Description (Summary)",
    "Status",
]


def init_excel(excel_path: str) -> pd.DataFrame:
    """
    Loads existing Excel log if it exists, otherwise creates a fresh DataFrame.
    Returns the DataFrame so new rows can be appended.
    """
    if os.path.exists(excel_path):
        logger.info(f"Loading existing job log: {excel_path}")
        df = pd.read_excel(excel_path)
        for column in COLUMNS:
            if column not in df.columns:
                df[column] = ""
        return df[COLUMNS]

    logger.info(f"Creating new job log: {excel_path}")
    return pd.DataFrame(columns=COLUMNS)


def load_seen_apply_urls(excel_path: str) -> set[str]:
    """
    Returns apply URLs already present in the Excel log so reruns only append
    newly discovered jobs.
    """
    if not os.path.exists(excel_path):
        return set()

    try:
        df = pd.read_excel(excel_path)
    except Exception as e:
        logger.warning(f"Could not load existing jobs: {e}")
        return set()

    if "Apply URL" not in df.columns:
        return set()

    return {
        str(url).strip()
        for url in df["Apply URL"].dropna().unique()
        if str(url).strip()
    }


def log_application(
    excel_path: str,
    company: str,
    role: str,
    location: str,
    source_site: str,
    apply_url: str,
    job_description_summary: str,
    status: str = "Discovered",
):
    """
    Appends a new row to the Excel log for one discovered job.
    Creates the file if it doesn't exist yet.
    """
    df = init_excel(excel_path)

    new_row = {
        "Timestamp": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
        "Company": company,
        "Role": role,
        "Location": location,
        "Source Site": source_site,
        "Apply URL": str(apply_url or "").strip(),
        "Job Description (Summary)": str(job_description_summary or "")[:500],
        "Status": status,
    }

    df = pd.concat([df, pd.DataFrame([new_row])], ignore_index=True)

    try:
        df.to_excel(excel_path, index=False)
        logger.info(f"Logged job: {role} @ {company} -> {excel_path}")
    except Exception as e:
        logger.error(f"Failed to save Excel log: {e}")
        raise
