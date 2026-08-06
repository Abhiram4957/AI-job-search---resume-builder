# AgentHire Database Documentation 🗄️

Detailed specification of the database schema, table definitions, indexes, migration procedures, and foreign key relationships.

---

## 1. Entity-Relationship (ER) Diagram

```mermaid
erDiagram
    CandidateProfile ||--o{ ATSAnalysis : "evaluated in"
    Job ||--o{ JobAnalysis : "analyzed as"
    JobAnalysis ||--o{ ATSAnalysis : "compared against"
    CandidateProfile ||--o{ ResumeOptimization : "optimized for"
    Job ||--o{ ResumeOptimization : "targeted by"
    ATSAnalysis ||--o{ ResumeOptimization : "guides"
    ResumeOptimization ||--o{ ResumeCriticReview : "reviewed by"
    ResumeOptimization ||--o{ GeneratedResume : "compiled into"
    CandidateProfile ||--o{ Application : "owns"
    Job ||--o{ Application : "applied to"
    GeneratedResume ||--o| Application : "attached to"
    PlannerExecution ||--o{ PlannerStepExecution : "contains"
```

---

## 2. Table Definitions

### 2.1 `candidate_profiles`
Stores raw and parsed candidate resume details.

| Column | Type | Constraints | Description |
| :--- | :--- | :--- | :--- |
| `id` | `VARCHAR(36)` | `PRIMARY KEY` | Unique ID |
| `full_name` | `VARCHAR(255)` | `NOT NULL` | Candidate's name |
| `email` | `VARCHAR(255)` | `NULLABLE` | Contact email |
| `phone` | `VARCHAR(50)` | `NULLABLE` | Contact phone |
| `location` | `VARCHAR(255)` | `NULLABLE` | City / Country |
| `primary_role` | `VARCHAR(255)` | `NULLABLE` | Inferred target job role |
| `resume_file_path`| `VARCHAR(1024)` | `NULLABLE` | Local path to original PDF |
| `raw_resume_text` | `TEXT` | `NULLABLE` | Full plain text extracted from PDF |
| `education_json` | `JSON / TEXT` | `NOT NULL` | Serialized list of education items |
| `skills_json` | `JSON / TEXT` | `NOT NULL` | Serialized list of technical skills |
| `experience_json` | `JSON / TEXT` | `NOT NULL` | Serialized list of work experiences |
| `projects_json` | `JSON / TEXT` | `NOT NULL` | Serialized list of projects |
| `certifications_json`| `JSON / TEXT` | `NOT NULL` | Serialized list of certifications |
| `achievements_json` | `JSON / TEXT` | `NOT NULL` | Serialized list of achievements |
| `links_json` | `JSON / TEXT` | `NOT NULL` | Serialized list of portfolio/LinkedIn links |
| `created_at` | `DATETIME` | `NOT NULL` | Timestamp created |
| `updated_at` | `DATETIME` | `NOT NULL` | Timestamp updated |

---

### 2.2 `jobs`
Stores job postings gathered from searches or manual insertion.

| Column | Type | Constraints | Description |
| :--- | :--- | :--- | :--- |
| `id` | `VARCHAR(36)` | `PRIMARY KEY` | Unique job ID |
| `title` | `VARCHAR(255)` | `NOT NULL` | Job role title |
| `company` | `VARCHAR(255)` | `NOT NULL` | Hiring company name |
| `location` | `VARCHAR(255)` | `NULLABLE` | Job location / Remote |
| `source` | `VARCHAR(100)` | `NULLABLE` | Source job board (LinkedIn, Indeed) |
| `apply_url` | `VARCHAR(2048)`| `NOT NULL` | Application web URL |
| `description` | `TEXT` | `NULLABLE` | Full job description text |
| `created_at` | `DATETIME` | `NOT NULL` | Timestamp stored |

---

### 2.3 `job_analyses`
Stores LLM-extracted structured requirements from job descriptions.

| Column | Type | Constraints | Description |
| :--- | :--- | :--- | :--- |
| `id` | `VARCHAR(36)` | `PRIMARY KEY` | Unique ID |
| `job_id` | `VARCHAR(36)` | `FOREIGN KEY (jobs.id)` | Target job |
| `required_skills_json` | `JSON / TEXT` | `NOT NULL` | Mandatory skills list |
| `preferred_skills_json`| `JSON / TEXT` | `NOT NULL` | Optional / preferred skills list |
| `responsibilities_json`| `JSON / TEXT` | `NOT NULL` | Core duties list |
| `technologies_json` | `JSON / TEXT` | `NOT NULL` | Tech stack keywords |
| `soft_skills_json` | `JSON / TEXT` | `NOT NULL` | Interpersonal skills |
| `keywords_json` | `JSON / TEXT` | `NOT NULL` | ATS target keywords |
| `summary` | `TEXT` | `NOT NULL` | AI job summary |
| `created_at` | `DATETIME` | `NOT NULL` | Timestamp created |

---

### 2.4 `ats_analyses`
Stores ATS match score evaluation results.

| Column | Type | Constraints | Description |
| :--- | :--- | :--- | :--- |
| `id` | `VARCHAR(36)` | `PRIMARY KEY` | Unique ID |
| `candidate_profile_id` | `VARCHAR(36)` | `FOREIGN KEY (candidate_profiles.id)` | Candidate evaluated |
| `job_analysis_id` | `VARCHAR(36)` | `FOREIGN KEY (job_analyses.id)` | Job requirement evaluated |
| `overall_score` | `INTEGER` | `NOT NULL` | Weighted score (0-100%) |
| `skill_match` | `INTEGER` | `NOT NULL` | Skill overlap % |
| `keyword_match` | `INTEGER` | `NOT NULL` | Keyword overlap % |
| `education_match` | `INTEGER` | `NOT NULL` | Education alignment % |
| `experience_match` | `INTEGER` | `NOT NULL` | Experience alignment % |
| `matching_skills_json` | `JSON / TEXT` | `NOT NULL` | Matching skills list |
| `missing_skills_json` | `JSON / TEXT` | `NOT NULL` | Missing skills list |
| `strengths_json` | `JSON / TEXT` | `NOT NULL` | Bulleted strengths |
| `weaknesses_json` | `JSON / TEXT` | `NOT NULL` | Bulleted weaknesses |
| `suggestions_json` | `JSON / TEXT` | `NOT NULL` | Recommended improvements |
| `created_at` | `DATETIME` | `NOT NULL` | Timestamp created |

---

### 2.5 `resume_optimizations`
Stores tailored resume versions generated for specific jobs.

| Column | Type | Constraints | Description |
| :--- | :--- | :--- | :--- |
| `id` | `VARCHAR(36)` | `PRIMARY KEY` | Unique ID |
| `candidate_profile_id` | `VARCHAR(36)` | `FOREIGN KEY` | Source candidate profile |
| `job_id` | `VARCHAR(36)` | `FOREIGN KEY` | Target job |
| `ats_analysis_id` | `VARCHAR(36)` | `FOREIGN KEY` | Reference ATS analysis |
| `optimized_summary` | `TEXT` | `NOT NULL` | Role-tailored summary |
| `optimized_skills_json` | `JSON / TEXT` | `NOT NULL` | Role-prioritized skills |
| `optimized_experience_json`| `JSON / TEXT` | `NOT NULL` | Tailored experience points |
| `optimized_projects_json` | `JSON / TEXT` | `NOT NULL` | Tailored project points |
| `keyword_plan_json` | `JSON / TEXT` | `NOT NULL` | Keywords injected |
| `created_at` | `DATETIME` | `NOT NULL` | Timestamp created |

---

### 2.6 `resume_critic_reviews`
Stores quality review evaluations created by the AI Critic node.

| Column | Type | Constraints | Description |
| :--- | :--- | :--- | :--- |
| `id` | `VARCHAR(36)` | `PRIMARY KEY` | Unique ID |
| `resume_optimization_id`| `VARCHAR(36)` | `FOREIGN KEY` | Optimization draft evaluated |
| `overall_status` | `VARCHAR(50)` | `NOT NULL` | `PASS` or `REVISION_REQUIRED` |
| `ats_score` | `INTEGER` | `NOT NULL` | Final ATS score % |
| `grammar_score` | `INTEGER` | `NOT NULL` | Grammar check score % |
| `readability_score` | `INTEGER` | `NOT NULL` | Readability score % |
| `keyword_score` | `INTEGER` | `NOT NULL` | Keyword coverage % |
| `hallucination_score` | `INTEGER` | `NOT NULL` | Truthfulness score % |
| `missing_keywords_json` | `JSON / TEXT` | `NOT NULL` | Keywords omitted |
| `critic_comments_json` | `JSON / TEXT` | `NOT NULL` | Detailed review comments |
| `created_at` | `DATETIME` | `NOT NULL` | Timestamp created |

---

### 2.7 `generated_resumes`
Tracks compiled DOCX and PDF resume files.

| Column | Type | Constraints | Description |
| :--- | :--- | :--- | :--- |
| `id` | `VARCHAR(36)` | `PRIMARY KEY` | Unique ID |
| `resume_optimization_id`| `VARCHAR(36)` | `FOREIGN KEY` | Optimization source |
| `review_id` | `VARCHAR(36)` | `FOREIGN KEY` | Critic review reference |
| `docx_path` | `VARCHAR(1024)` | `NOT NULL` | File path to `.docx` file |
| `pdf_path` | `VARCHAR(1024)` | `NOT NULL` | File path to `.pdf` file |
| `template_name` | `VARCHAR(100)` | `NOT NULL` | Visual layout template |
| `created_at` | `DATETIME` | `NOT NULL` | Timestamp created |

---

### 2.8 `applications`
Tracks job applications and recruitment status.

| Column | Type | Constraints | Description |
| :--- | :--- | :--- | :--- |
| `id` | `VARCHAR(36)` | `PRIMARY KEY` | Unique ID |
| `candidate_id` | `VARCHAR(36)` | `FOREIGN KEY` | Candidate applicant |
| `job_id` | `VARCHAR(36)` | `FOREIGN KEY` | Applied job |
| `generated_resume_id` | `VARCHAR(36)` | `FOREIGN KEY, NULLABLE` | Attached tailored resume |
| `application_status` | `VARCHAR(50)` | `NOT NULL` | Application status |
| `application_date` | `DATETIME` | `NULLABLE` | Date submitted |
| `notes` | `TEXT` | `NULLABLE` | User notes |
| `recruiter_name` | `VARCHAR(255)` | `NULLABLE` | Primary contact name |
| `recruiter_email` | `VARCHAR(255)` | `NULLABLE` | Primary contact email |
| `interview_date` | `DATETIME` | `NULLABLE` | Scheduled interview |
| `created_at` | `DATETIME` | `NOT NULL` | Timestamp created |

---

### 2.9 `planner_executions` & `planner_step_executions`
Stores multi-agent workflow execution runs and node execution timings.

---

## 3. Database Migrations with Alembic

Alembic manages database schema versions located in `alembic/versions/`.

```bash
# Generate a new migration revision based on model changes
alembic revision --autogenerate -m "Add new field to applications"

# Apply pending migrations to database
alembic upgrade head

# Rollback last migration
alembic downgrade -1
```
