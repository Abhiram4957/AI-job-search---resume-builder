"""Job Search Excel Tracker application entry point."""

from __future__ import annotations

import logging
import os
import sys
from dataclasses import dataclass
from pathlib import Path

try:
    from dotenv import load_dotenv

    from src.job_scraper import scrape_all_sites
    from src.storage import load_seen_apply_urls, log_application
except ImportError as error:
    logging.basicConfig(level=logging.ERROR, format="%(levelname)s: %(message)s")
    logging.getLogger(__name__).error(
        "A required dependency is unavailable (%s). Install project dependencies first: "
        "python -m pip install -r requirements.txt",
        error.name or error,
    )
    raise SystemExit(1) from error


PROJECT_ROOT = Path(__file__).resolve().parent
DEFAULT_SEARCH_KEYWORDS = "software engineer"
DEFAULT_LOCATION = "India"
DEFAULT_MAX_JOBS_PER_SITE = 10
DEFAULT_LOG_LEVEL = "INFO"


class ConfigurationError(ValueError):
    """Raised when application configuration is invalid."""


@dataclass(frozen=True)
class AppConfig:
    """Validated configuration required by the job-search workflow."""

    search_keywords: list[str]
    locations: list[str]
    max_jobs_per_site: int
    excel_log_path: Path
    log_level: int


def setup_logging(log_level: int = logging.INFO) -> None:
    """Configure consistent console and file logging for the application."""
    log_dir = PROJECT_ROOT / "logs"
    log_dir.mkdir(exist_ok=True)

    logging.basicConfig(
        level=log_level,
        format="%(asctime)s [%(levelname)s] %(name)s - %(message)s",
        handlers=[
            logging.StreamHandler(),
            logging.FileHandler(log_dir / "agent.log", mode="a", encoding="utf-8"),
        ],
        force=True,
    )


logger = logging.getLogger("agenthire.main")


def _split_env_list(value: str) -> list[str]:
    return [item.strip() for item in value.split(",") if item.strip()]


def _get_log_level(value: str) -> int:
    normalized_value = value.strip().upper()
    level = getattr(logging, normalized_value, None)
    if not isinstance(level, int):
        allowed_levels = ", ".join(("DEBUG", "INFO", "WARNING", "ERROR", "CRITICAL"))
        raise ConfigurationError(f"LOG_LEVEL must be one of: {allowed_levels}.")
    return level


def _get_positive_integer(name: str, value: str) -> int:
    try:
        parsed_value = int(value)
    except ValueError as error:
        raise ConfigurationError(f"{name} must be a positive integer; received {value!r}.") from error

    if parsed_value < 1:
        raise ConfigurationError(f"{name} must be greater than zero; received {parsed_value}.")
    return parsed_value


def load_config() -> AppConfig:
    """Load and validate environment-based configuration without exposing secrets."""
    env_path = PROJECT_ROOT / ".env"
    if env_path.exists():
        load_dotenv(env_path, override=False)
    else:
        logging.getLogger("agenthire.config").info(
            "No .env file found at %s; using environment values and documented defaults.",
            env_path,
        )

    search_keywords = _split_env_list(os.getenv("SEARCH_KEYWORDS", DEFAULT_SEARCH_KEYWORDS))
    locations = _split_env_list(os.getenv("LOCATION", DEFAULT_LOCATION))

    if not search_keywords:
        raise ConfigurationError(
            "SEARCH_KEYWORDS is empty. Set at least one comma-separated search keyword in .env."
        )
    if not locations:
        raise ConfigurationError(
            "LOCATION is empty. Set at least one comma-separated location in .env."
        )

    max_jobs_per_site = _get_positive_integer(
        "MAX_JOBS_PER_SITE",
        os.getenv("MAX_JOBS_PER_SITE", str(DEFAULT_MAX_JOBS_PER_SITE)),
    )
    log_level = _get_log_level(os.getenv("LOG_LEVEL", DEFAULT_LOG_LEVEL))

    return AppConfig(
        search_keywords=search_keywords,
        locations=locations,
        max_jobs_per_site=max_jobs_per_site,
        excel_log_path=PROJECT_ROOT / "data" / "applications.xlsx",
        log_level=log_level,
    )


def main() -> None:
    """Search configured job boards and append newly discovered jobs to Excel."""
    setup_logging()
    try:
        config = load_config()
    except ConfigurationError as error:
        logger.error("Configuration error: %s", error)
        raise

    logging.getLogger().setLevel(config.log_level)
    logger.info("=" * 60)
    logger.info("AI Job Search Agent - Starting Up")
    logger.info("=" * 60)
    logger.info(
        "Configuration loaded: %d keyword(s), %d location(s), %d jobs per source.",
        len(config.search_keywords),
        len(config.locations),
        config.max_jobs_per_site,
    )

    config.excel_log_path.parent.mkdir(exist_ok=True)
    seen_urls = load_seen_apply_urls(str(config.excel_log_path))
    newly_discovered_jobs: list[dict] = []

    for keyword in config.search_keywords:
        for location in config.locations:
            logger.info("Searching for '%s' in '%s'...", keyword, location)
            found_jobs = scrape_all_sites(keyword, location, config.max_jobs_per_site)

            for job in found_jobs:
                apply_url = str(job.get("apply_url") or "").strip()
                if apply_url and apply_url in seen_urls:
                    logger.debug(
                        "Skipping existing job: %s @ %s",
                        job.get("title", "N/A"),
                        job.get("company", "N/A"),
                    )
                    continue

                newly_discovered_jobs.append(job)
                if apply_url:
                    seen_urls.add(apply_url)

    if not newly_discovered_jobs:
        logger.warning("No new jobs found. Existing Excel entries were skipped.")
        return

    for index, job in enumerate(newly_discovered_jobs, start=1):
        logger.info(
            "[%d/%d] Logging %s @ %s",
            index,
            len(newly_discovered_jobs),
            job.get("title", "N/A"),
            job.get("company", "N/A"),
        )
        log_application(
            excel_path=str(config.excel_log_path),
            company=job.get("company", "N/A"),
            role=job.get("title", "N/A"),
            location=job.get("location", "N/A"),
            source_site=job.get("source", "N/A"),
            apply_url=job.get("apply_url", "N/A"),
            job_description_summary=job.get("description", "N/A"),
            status="Discovered",
        )

    logger.info("=" * 60)
    logger.info("DONE! Logged %d new jobs. Check data/applications.xlsx", len(newly_discovered_jobs))
    logger.info("=" * 60)


if __name__ == "__main__":
    try:
        main()
    except ConfigurationError:
        sys.exit(2)
