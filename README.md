# AI Job Application Agent

Automatically finds matching job listings, tailors your resume for each one, and logs everything to Excel for manual review and application.

## Quick Start

### 1. Set Up Environment
```bash
# Create a virtual environment (recommended)
python -m venv venv
venv\Scripts\activate      # Windows

# Install all dependencies
pip install -r requirements.txt

# Install Playwright's browser engine (used optionally)
playwright install chromium
```

### 2. Add Your Resume
Place your resume PDF inside the `data/` folder:
```
data/
  my_resume.pdf   ← put your PDF here
```

### 3. Configure Settings
Edit `.env` to set your search preferences:
```
GROQ_API_KEY=your_key_here
SEARCH_KEYWORDS=data analyst
LOCATION=India
MAX_JOBS_PER_SITE=5
```

### 4. Run the Agent
```bash
python main.py
```

---

## What It Does

| Step | Action |
|------|--------|
| 1 | Reads your PDF resume and extracts skills, experience, education via Groq |
| 2 | Scrapes Internshala, Indeed, and Naukri for matching job roles |
| 3 | For each job, generates a tailored `.docx` resume using Groq |
| 4 | Logs all jobs to `data/applications.xlsx` for your review |

---

## Output Files

```
data/
  applications.xlsx          ← All jobs found + tailored resume paths
  tailored_resumes/
    Company_Role.docx        ← One tailored resume per job
logs/
  agent.log                  ← Full debug log for troubleshooting
```

---

## Notes & Limitations

- **No auto-apply**: The agent prepares everything; you apply manually via the links in the Excel file.
- **Scraping may break**: If a site redesigns its HTML, the scrapers may need selectors updated. Check `logs/agent.log` for warnings.
- **Rate limiting**: The agent waits 1.5s between each page request to stay polite.
- **Free resources only**: Uses Groq free tier, no paid APIs.
