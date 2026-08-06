"""Database-backed service for the existing job-board scraper."""

from __future__ import annotations

import logging
from dataclasses import dataclass

from sqlalchemy import select
from sqlalchemy.orm import Session

from app.models.job import Job
from src.job_scraper import scrape_all_sites


logger = logging.getLogger(__name__)


@dataclass(frozen=True)
class JobSearchSummary:
    """Counts produced by one job search request."""

    jobs_found: int
    new_jobs: int
    duplicates: int


class JobService:
    """Runs existing scrapers and persists normalized job listings."""

    def search_and_store(
        self,
        database_session: Session,
        *,
        keywords: str,
        location: str,
        max_jobs: int,
    ) -> JobSearchSummary:
        """Run all existing scrapers and save jobs not already known by Apply URL."""
        try:
            discovered_jobs = scrape_all_sites(keywords, location, max_jobs)
        except Exception:
            logger.exception("Job search failed for keywords=%r, location=%r.", keywords, location)
            return JobSearchSummary(jobs_found=0, new_jobs=0, duplicates=0)

        apply_urls = {
            self._clean_value(job.get("apply_url"))
            for job in discovered_jobs
            if self._clean_value(job.get("apply_url"))
        }
        existing_urls = set()
        if apply_urls:
            existing_urls = set(
                database_session.scalars(select(Job.apply_url).where(Job.apply_url.in_(apply_urls))).all()
            )

        new_jobs = 0
        duplicates = 0
        seen_urls = set(existing_urls)

        for discovered_job in discovered_jobs:
            apply_url = self._clean_value(discovered_job.get("apply_url"))
            if not apply_url or apply_url in seen_urls:
                duplicates += 1
                continue

            database_session.add(
                Job(
                    title=self._clean_value(discovered_job.get("title")) or "N/A",
                    company=self._clean_value(discovered_job.get("company")) or "N/A",
                    location=self._clean_value(discovered_job.get("location")) or None,
                    source=self._clean_value(discovered_job.get("source")) or None,
                    apply_url=apply_url,
                    description=self._clean_value(discovered_job.get("description")) or None,
                )
            )
            seen_urls.add(apply_url)
            new_jobs += 1

        if new_jobs:
            try:
                database_session.commit()
            except Exception:
                database_session.rollback()
                logger.exception("Could not store discovered jobs.")
                raise

        return JobSearchSummary(
            jobs_found=len(discovered_jobs),
            new_jobs=new_jobs,
            duplicates=duplicates,
        )

    @staticmethod
    def _clean_value(value: object) -> str:
        return str(value or "").strip()
