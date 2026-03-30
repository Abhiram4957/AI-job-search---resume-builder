# AI Job Search and Resume Builder

This project helps automate the early part of a job search workflow. It reads a base resume PDF, uses the Groq API to structure the profile, scrapes matching jobs from public job portals, creates tailored `.docx` resumes for each role, and logs everything in an Excel sheet for manual review.

The project is designed to speed up job discovery and resume customization, while still keeping the final application step in your control.

## Features

- Extracts text from a base resume PDF using `pdfplumber`
- Uses Groq to analyze the resume into structured sections
- Searches jobs using configurable keywords and locations
- Scrapes public listings from Internshala, Indeed, Naukri, TimesJobs, and a basic Glassdoor fallback
- Generates job-specific `.docx` resumes using `python-docx`
- Logs discovered roles and generated resume paths into `data/applications.xlsx`
- Avoids duplicate entries by checking existing application URLs
- Writes runtime logs to `logs/agent.log`

## Tech Stack

- Python
- Groq API
- Requests
- Beautiful Soup
- pdfplumber
- python-docx
- pandas / openpyxl

## Project Structure

```text
resume_builder/
|-- data/
|   |-- tailored_resumes/
|   |-- applications.xlsx
|-- logs/
|   |-- agent.log
|-- src/
|   |-- job_scraper.py
|   |-- llm_utils.py
|   |-- resume_parser.py
|   |-- resume_tailor.py
|   |-- storage.py
|-- launcher.py
|-- main.py
|-- requirements.txt
|-- .env.example
```

## How It Works

1. The app finds the first resume PDF in the `data/` folder.
2. It extracts the raw text and sends it to Groq for structured profile analysis.
3. It searches job boards using the keywords and locations from `.env`.
4. For each new job, it asks Groq to tailor the resume content to that role.
5. It saves a tailored `.docx` resume in `data/tailored_resumes/`.
6. It logs the result to `data/applications.xlsx` for manual follow-up.

## Local Setup

### Prerequisites

- Python 3.10 or newer
- `pip`
- Internet access for job scraping and Groq API calls
- A Groq API key

### 1. Clone the repository

```bash
git clone https://github.com/Abhiram4957/AI-job-search---resume-builder.git
cd AI-job-search---resume-builder
```

### 2. Create a virtual environment

Windows:

```bash
python -m venv venv
venv\Scripts\activate
```

macOS/Linux:

```bash
python3 -m venv venv
source venv/bin/activate
```

### 3. Install dependencies

```bash
pip install -r requirements.txt
```

### 4. Create a `.env` file

Copy `.env.example` to `.env` and update the values:

```bash
copy .env.example .env
```

macOS/Linux:

```bash
cp .env.example .env
```

If neither command is available, create `.env` manually with the same keys.

Example:

```env
GROQ_API_KEY=your_groq_api_key_here
SEARCH_KEYWORDS=software engineer, software developer, data analyst
LOCATION=Hyderabad, Remote
MAX_JOBS_PER_SITE=5
```

### 5. Add your resume PDF

Place your base resume PDF inside the `data/` directory.

Example:

```text
data/
|-- my_resume.pdf
```

The application reads the first PDF it finds in that folder.

### 6. Run the project

Recommended:

```bash
python launcher.py
```

Direct run:

```bash
python main.py
```

## Configuration

Environment variables used by the app:

- `GROQ_API_KEY`: your Groq API key
- `SEARCH_KEYWORDS`: comma-separated job titles or role keywords
- `LOCATION`: comma-separated job locations
- `MAX_JOBS_PER_SITE`: maximum number of jobs to fetch from each source for each keyword/location combination

## Output

After a successful run, you should see:

- `data/applications.xlsx`: job tracking sheet with company, role, source, URL, resume path, and status
- `data/tailored_resumes/`: generated tailored resumes in `.docx` format
- `logs/agent.log`: execution logs and scraper/debug information

## Notes and Limitations

- This project does not auto-apply to jobs. It prepares the data and tailored resumes for manual application.
- Job portal HTML can change at any time, so some scrapers may need selector updates.
- Some sites may block repeated requests or bot-like traffic.
- The current scraper URLs and defaults are mainly oriented toward India-based job searches.
- A valid Groq API key is required for resume analysis and tailoring.

## Troubleshooting

- If no jobs are found, try simpler keywords or different locations.
- If Groq calls fail, confirm that `GROQ_API_KEY` is set correctly in `.env`.
- If resume generation fails for some jobs, the app will try to save a default resume structure instead.
- Check `logs/agent.log` for request failures, scraping issues, and runtime errors.

## Future Improvements

- Add unit tests for parsing and storage logic
- Add a one-command bootstrap script for faster onboarding
- Improve scraper resilience for anti-bot changes
- Add filtering or ranking for job relevance
- Support more export formats and templates
