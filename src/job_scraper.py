"""
job_scraper.py
--------------
Scrapes job listings from Internshala, Indeed, and Naukri.
Uses requests + BeautifulSoup to parse HTML job cards.
Returns a list of job dicts: {title, company, location, description, apply_url, source}.
"""

import logging
import time
import requests
from bs4 import BeautifulSoup

logger = logging.getLogger(__name__)

# Mimic a real browser so sites don't block us immediately
HEADERS = {
    "User-Agent": (
        "Mozilla/5.0 (Windows NT 10.0; Win64; x64) "
        "AppleWebKit/537.36 (KHTML, like Gecko) "
        "Chrome/120.0.0.0 Safari/537.36"
    ),
    "Accept-Language": "en-US,en;q=0.9",
}


def _safe_get(url: str, timeout: int = 15) -> BeautifulSoup | None:
    """
    Helper: makes an HTTP GET request and returns a BeautifulSoup object.
    Returns None if the request fails, so callers can skip gracefully.
    """
    try:
        logger.debug(f"GET {url}")
        resp = requests.get(url, headers=HEADERS, timeout=timeout)
        resp.raise_for_status()
        return BeautifulSoup(resp.text, "lxml")
    except requests.exceptions.RequestException as e:
        logger.warning(f"Request failed for {url}: {e}")
        return None


# ---------------------------------------------------------------------------
# Internshala scraper
# ---------------------------------------------------------------------------

def scrape_internshala(keywords: str, max_jobs: int = 5) -> list[dict]:
    """
    Scrapes Internshala jobs page for the given keywords.
    URL pattern: https://internshala.com/jobs/keywords-<kw>/
    """
    jobs = []
    kw_slug = keywords.strip().replace(" ", "-")
    url = f"https://internshala.com/jobs/keywords-{kw_slug}/"
    logger.info(f"[Internshala] Scraping: {url}")

    soup = _safe_get(url)
    if not soup:
        logger.warning("[Internshala] Could not fetch page.")
        return jobs

    # Each job listing is inside a container with class 'individual_internship'
    cards = soup.find_all("div", class_="individual_internship")
    logger.info(f"[Internshala] Found {len(cards)} job cards.")

    for card in cards[:max_jobs]:
        try:
            title_tag = card.find("h3", class_="job-internship-name") or card.find("h3")
            company_tag = card.find("h4", class_="company-name") or card.find("p", class_="company-name")
            location_tag = card.find("div", id=lambda x: x and "location" in str(x).lower())
            link_tag = card.find("a", class_="job-title-href") or card.find("a")

            title = title_tag.get_text(strip=True) if title_tag else "N/A"
            company = company_tag.get_text(strip=True) if company_tag else "N/A"
            location = location_tag.get_text(strip=True) if location_tag else "N/A"
            apply_url = "https://internshala.com" + link_tag["href"] if link_tag and link_tag.get("href") else url

            # Fetch the job detail page to get the full description
            desc = _fetch_internshala_description(apply_url)

            jobs.append({
                "title": title,
                "company": company,
                "location": location,
                "description": desc,
                "apply_url": apply_url,
                "source": "Internshala",
            })
            logger.info(f"  [Internshala] Collected: {title} @ {company}")
            time.sleep(1.5)  # Polite delay between requests
        except Exception as e:
            logger.warning(f"  [Internshala] Error parsing card: {e}")
            continue

    return jobs


def _fetch_internshala_description(job_url: str) -> str:
    """Fetches the full job description from an individual Internshala job page."""
    soup = _safe_get(job_url)
    if not soup:
        return "Description not available."
    desc_div = soup.find("div", class_="internship-heading-container") or \
               soup.find("div", id="job_description") or \
               soup.find("div", class_="text-container")
    if desc_div:
        return desc_div.get_text(separator="\n", strip=True)
    return "Description not available."


# ---------------------------------------------------------------------------
# Indeed scraper
# ---------------------------------------------------------------------------

def scrape_indeed(keywords: str, location: str = "India", max_jobs: int = 5) -> list[dict]:
    """
    Scrapes Indeed India for job listings matching keywords and location.
    URL: https://in.indeed.com/jobs?q=<keywords>&l=<location>
    """
    jobs = []
    kw_encoded = keywords.replace(" ", "+")
    loc_encoded = location.replace(" ", "+")
    url = f"https://in.indeed.com/jobs?q={kw_encoded}&l={loc_encoded}"
    logger.info(f"[Indeed] Scraping: {url}")

    soup = _safe_get(url)
    if not soup:
        logger.warning("[Indeed] Could not fetch page (may be bot-blocked).")
        return jobs

    # Job cards are inside <div class="job_seen_beacon"> or <li> elements
    cards = soup.find_all("div", class_="job_seen_beacon")
    if not cards:
        # Fallback: try alternate selectors
        cards = soup.find_all("a", class_="tapItem")
    logger.info(f"[Indeed] Found {len(cards)} job cards.")

    for card in cards[:max_jobs]:
        try:
            title_tag = card.find("span", attrs={"title": True}) or card.find("h2")
            company_tag = card.find("span", class_="companyName") or card.find("div", class_="company_location")
            location_tag = card.find("div", class_="companyLocation")
            link_tag = card.find("a")

            title = title_tag.get_text(strip=True) if title_tag else "N/A"
            company = company_tag.get_text(strip=True) if company_tag else "N/A"
            location_text = location_tag.get_text(strip=True) if location_tag else location
            href = link_tag["href"] if link_tag and link_tag.get("href") else ""
            apply_url = f"https://in.indeed.com{href}" if href.startswith("/") else href or url

            # Get a quick description snippet from the card itself
            snippet_tag = card.find("div", class_="job-snippet") or card.find("ul")
            description = snippet_tag.get_text(separator="\n", strip=True) if snippet_tag else "See job posting."

            jobs.append({
                "title": title,
                "company": company,
                "location": location_text,
                "description": description,
                "apply_url": apply_url,
                "source": "Indeed",
            })
            logger.info(f"  [Indeed] Collected: {title} @ {company}")
            time.sleep(1.5)
        except Exception as e:
            logger.warning(f"  [Indeed] Error parsing card: {e}")
            continue

    return jobs


# ---------------------------------------------------------------------------
# Naukri scraper
# ---------------------------------------------------------------------------

def scrape_naukri(keywords: str, location: str = "India", max_jobs: int = 5) -> list[dict]:
    """
    Scrapes Naukri for job listings.
    URL: https://www.naukri.com/<keywords>-jobs?k=<keywords>&l=<location>
    """
    jobs = []
    kw_slug = keywords.strip().replace(" ", "-")
    kw_encoded = keywords.replace(" ", "%20")
    loc_encoded = location.replace(" ", "%20")
    url = f"https://www.naukri.com/{kw_slug}-jobs?k={kw_encoded}&l={loc_encoded}"
    logger.info(f"[Naukri] Scraping: {url}")

    soup = _safe_get(url)
    if not soup:
        logger.warning("[Naukri] Could not fetch page.")
        return jobs

    # Naukri job cards are usually in <article class="jobTuple"> or similar
    cards = soup.find_all("article", class_=lambda x: x and "jobTuple" in str(x))
    if not cards:
        # Newer layout fallback
        cards = soup.find_all("div", class_=lambda x: x and "srp-jobtuple" in str(x).lower())
    logger.info(f"[Naukri] Found {len(cards)} job cards.")

    for card in cards[:max_jobs]:
        try:
            title_tag = card.find("a", class_=lambda x: x and "title" in str(x).lower())
            company_tag = card.find("a", class_=lambda x: x and "company" in str(x).lower())
            location_tag = card.find("li", class_=lambda x: x and "location" in str(x).lower())
            desc_tag = card.find("ul", class_="tags-gt") or card.find("div", class_=lambda x: x and "desc" in str(x).lower())

            title = title_tag.get_text(strip=True) if title_tag else "N/A"
            company = company_tag.get_text(strip=True) if company_tag else "N/A"
            location_text = location_tag.get_text(strip=True) if location_tag else location
            apply_url = title_tag["href"] if title_tag and title_tag.get("href") else url
            description = desc_tag.get_text(separator="\n", strip=True) if desc_tag else "See job posting."

            jobs.append({
                "title": title,
                "company": company,
                "location": location_text,
                "description": description,
                "apply_url": apply_url,
                "source": "Naukri",
            })
            logger.info(f"  [Naukri] Collected: {title} @ {company}")
            time.sleep(1.5)
        except Exception as e:
            logger.warning(f"  [Naukri] Error parsing card: {e}")
            continue

    return jobs


# ---------------------------------------------------------------------------
# Glassdoor (Public Search Fallback)
# ---------------------------------------------------------------------------

def scrape_glassdoor(keywords: str, location: str = "India", max_jobs: int = 5) -> list[dict]:
    """
    Glassdoor is highly protected. This is a basic attempt using their job search URL.
    """
    jobs = []
    kw_slug = keywords.replace(" ", "-")
    loc_slug = location.replace(" ", "-")
    url = f"https://www.glassdoor.co.in/Job/{loc_slug}-{kw_slug}-jobs-SRCH_IL.0,9_IN115_KO10,27.htm"
    logger.info(f"[Glassdoor] Scraping: {url}")

    soup = _safe_get(url)
    if not soup:
        return jobs

    # Glassdoor often blocks requests. If we get content, try to parse.
    cards = soup.find_all("li", class_=lambda x: x and "JobCard" in str(x))
    logger.info(f"[Glassdoor] Found {len(cards)} job cards.")

    for card in cards[:max_jobs]:
        try:
            title_tag = card.find("a", class_=lambda x: x and "JobCard_jobTitle" in str(x))
            company_tag = card.find("span", class_=lambda x: x and "JobCard_employerName" in str(x))
            
            title = title_tag.get_text(strip=True) if title_tag else "N/A"
            company = company_tag.get_text(strip=True) if company_tag else "N/A"
            apply_url = "https://www.glassdoor.co.in" + title_tag["href"] if title_tag else url
            
            jobs.append({
                "title": title,
                "company": company,
                "location": location,
                "description": "See Glassdoor for details.",
                "apply_url": apply_url,
                "source": "Glassdoor",
            })
        except Exception as error:
            logger.warning("  [Glassdoor] Error parsing card: %s", error)
            continue
    return jobs

# ---------------------------------------------------------------------------
# TimesJobs scraper
# ---------------------------------------------------------------------------

def scrape_timesjobs(keywords: str, location: str = "India", max_jobs: int = 5) -> list[dict]:
    """
    Scrapes TimesJobs.
    URL: https://www.timesjobs.com/candidate/job-search.html?searchType=personalizedSearch&keywords=<kw>&location=<loc>
    """
    jobs = []
    kw_encoded = keywords.replace(" ", "+")
    loc_encoded = location.replace(" ", "+")
    url = f"https://www.timesjobs.com/candidate/job-search.html?searchType=personalizedSearch&keywords={kw_encoded}&location={loc_encoded}"
    logger.info(f"[TimesJobs] Scraping: {url}")

    soup = _safe_get(url)
    if not soup:
        return jobs

    cards = soup.find_all("li", class_="clearfix job-bx wht-shd-bx")
    logger.info(f"[TimesJobs] Found {len(cards)} job cards.")

    for card in cards[:max_jobs]:
        try:
            title_tag = card.find("h2").find("a")
            company_tag = card.find("h3", class_="joblist-comp-name")
            location_tag = card.find("span", attrs={"title": True})
            
            title = title_tag.get_text(strip=True)
            company = company_tag.get_text(strip=True).split("(")[0].strip()
            location_text = location_tag.get_text(strip=True) if location_tag else location
            apply_url = title_tag["href"]
            
            snippet = card.find("ul", class_="list-job-dtl").get_text(strip=True)
            
            jobs.append({
                "title": title,
                "company": company,
                "location": location_text,
                "description": snippet,
                "apply_url": apply_url,
                "source": "TimesJobs",
            })
            logger.info(f"  [TimesJobs] Collected: {title} @ {company}")
        except Exception as error:
            logger.warning("  [TimesJobs] Error parsing card: %s", error)
            continue
    return jobs

# ---------------------------------------------------------------------------
# Aggregate all scrapers
# ---------------------------------------------------------------------------

def scrape_all_sites(keywords: str, location: str = "India", max_jobs_per_site: int = 5) -> list[dict]:
    """
    Runs all scrapers in sequence and combines results.
    Returns a flat list of all job dicts found.
    """
    logger.info(f"Starting full scrape — keywords='{keywords}', location='{location}', max/site={max_jobs_per_site}")
    all_jobs = []

    scrapers = [
        (lambda: scrape_internshala(keywords, max_jobs_per_site), "Internshala"),
        (lambda: scrape_indeed(keywords, location, max_jobs_per_site), "Indeed"),
        (lambda: scrape_naukri(keywords, location, max_jobs_per_site), "Naukri"),
        (lambda: scrape_timesjobs(keywords, location, max_jobs_per_site), "TimesJobs"),
        (lambda: scrape_glassdoor(keywords, location, max_jobs_per_site), "Glassdoor"),
    ]

    for scraper_fn, name in scrapers:
        logger.info(f"--- Scraping {name} ---")
        try:
            results = scraper_fn()
            all_jobs.extend(results)
            logger.info(f"{name}: {len(results)} jobs collected.")
        except Exception as e:
            logger.error(f"{name} scraper crashed: {e}")

    logger.info(f"Total jobs collected across all sites: {len(all_jobs)}")
    return all_jobs
