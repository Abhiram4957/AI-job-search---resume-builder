# AgentHire API Documentation 📖

Complete API specification for the AgentHire FastAPI REST service.

---

## General Specification

- **Base URL**: `http://127.0.0.1:8000/api/v1` (or proxied via `/api/v1`)
- **Headers**:
  - `Accept: application/json`
  - `Content-Type: application/json` (except for multipart file uploads)
- **Authentication**: Public local access by default. Bearer token support via header `Authorization: Bearer <token>`.

---

## 1. System & Health

### Health Check
- **Method**: `GET`
- **Endpoint**: `/health`
- **Description**: Returns backend operational status.
- **Response** (`200 OK`):
  ```json
  { "status": "ok" }
  ```

### Root Metadata
- **Method**: `GET`
- **Endpoint**: `/`
- **Description**: Returns service metadata and API docs URL.
- **Response** (`200 OK`):
  ```json
  { "name": "AgentHire API", "version": "0.1.0", "docs": "/docs" }
  ```

---

## 2. Dashboard

### Get Dashboard Summary
- **Method**: `GET`
- **Endpoint**: `/api/v1/dashboard/summary`
- **Description**: Returns aggregated metrics, chart distributions, and recent activities for the main dashboard.
- **Response** (`200 OK`):
  ```json
  {
    "cards": {
      "total_candidates": 5,
      "total_jobs": 12,
      "generated_resumes": 8,
      "applications": 10,
      "planner_executions": 4
    },
    "charts": {
      "applications_by_status": [{ "status": "Applied", "count": 4 }],
      "applications_over_time": [{ "date": "2026-08-06", "count": 2 }],
      "planner_status": [{ "status": "SUCCESS", "count": 3 }],
      "ats_score_distribution": [{ "range": "80-100%", "count": 5 }]
    },
    "recent_activity": {
      "candidates": [],
      "jobs": [],
      "planner_executions": [],
      "generated_resumes": []
    }
  }
  ```

---

## 3. Resumes & Candidates

### Upload & Parse Resume
- **Method**: `POST`
- **Endpoint**: `/api/v1/resumes/upload`
- **Content-Type**: `multipart/form-data`
- **Request Body**:
  - `resume`: File (PDF file, max 10MB)
- **Response** (`201 Created`): `CandidateProfileRead`
  ```json
  {
    "id": "cand_123",
    "full_name": "Abhiram G",
    "email": "abhiram@example.com",
    "phone": "+91 9876543210",
    "skills": ["Python", "FastAPI", "React", "TypeScript"],
    "education": ["B.Tech in Computer Science"],
    "experience": ["Software Engineer at Acme Corp"],
    "projects": ["AgentHire AI Platform"],
    "certifications": ["AWS Certified Developer"],
    "created_at": "2026-08-06T10:00:00Z"
  }
  ```
- **Status Codes**: `201 Created`, `400 Bad Request`, `422 Unprocessable Entity`.

### List Candidates
- **Method**: `GET`
- **Endpoint**: `/api/v1/candidates`
- **Response** (`200 OK`): `Array<CandidateProfileRead>`

### Get Candidate Profile by ID
- **Method**: `GET`
- **Endpoint**: `/api/v1/candidate-profile/{candidate_id}`
- **Response** (`200 OK`): `CandidateProfileRead`
- **Status Codes**: `200 OK`, `404 Not Found`.

---

## 4. Jobs & Job Analysis

### List Stored Jobs
- **Method**: `GET`
- **Endpoint**: `/api/v1/jobs`
- **Response** (`200 OK`): `Array<JobRead>`

### Get Job by ID
- **Method**: `GET`
- **Endpoint**: `/api/v1/jobs/{job_id}`
- **Response** (`200 OK`): `JobRead`
- **Status Codes**: `200 OK`, `404 Not Found`.

### Search & Scrape Jobs
- **Method**: `POST`
- **Endpoint**: `/api/v1/jobs/search`
- **Request Payload**:
  ```json
  {
    "keywords": "React Developer",
    "location": "Remote",
    "max_jobs": 10
  }
  ```
- **Response** (`200 OK`):
  ```json
  {
    "jobs_found": 10,
    "new_jobs": 8,
    "duplicates": 2
  }
  ```

### Analyze Job Description
- **Method**: `POST`
- **Endpoint**: `/api/v1/jobs/{job_id}/analyze`
- **Description**: Triggers LLM analysis to extract structured requirements.
- **Response** (`200 OK`): `JobAnalysisRead`
  ```json
  {
    "id": "jda_123",
    "job_id": "job_123",
    "job_title": "Senior Frontend Engineer",
    "company": "Acme Corp",
    "required_skills": ["React", "TypeScript", "Tailwind CSS"],
    "preferred_skills": ["Next.js", "GraphQL"],
    "technologies": ["Vite", "Jest"],
    "responsibilities": ["Build responsive interfaces"],
    "summary": "Full-time frontend position focusing on modern React architectures."
  }
  ```

### Get Stored Job Analysis
- **Method**: `GET`
- **Endpoint**: `/api/v1/jobs/{job_id}/analysis`
- **Response** (`200 OK`): `JobAnalysisRead`
- **Status Codes**: `200 OK`, `404 Not Found`.

---

## 5. ATS Score Analysis

### Run ATS Compatibility Analysis
- **Method**: `POST`
- **Endpoint**: `/api/v1/jobs/{job_id}/ats-analysis`
- **Query Parameters**:
  - `candidate_id` (string, required)
  - `force` (boolean, default: `false`)
- **Response** (`201 Created`): `ATSAnalysisRead`
  ```json
  {
    "id": "ats_123",
    "candidate_profile_id": "cand_123",
    "job_analysis_id": "jda_123",
    "overall_score": 85,
    "skill_match": 90,
    "keyword_match": 80,
    "education_match": 100,
    "experience_match": 85,
    "matching_skills": ["React", "TypeScript"],
    "missing_skills": ["GraphQL"],
    "strengths": ["Strong frontend foundation"],
    "weaknesses": ["Lacks GraphQL experience"],
    "suggestions": ["Highlight REST API experience"]
  }
  ```

### Get ATS Analysis by ID
- **Method**: `GET`
- **Endpoint**: `/api/v1/ats-analysis/{analysis_id}`
- **Response** (`200 OK`): `ATSAnalysisRead`

---

## 6. Resume Optimization

### Generate Tailored Resume Optimization
- **Method**: `POST`
- **Endpoint**: `/api/v1/jobs/{job_id}/optimize-resume`
- **Query Parameters**:
  - `candidate_id` (string, required)
  - `force` (boolean, default: `false`)
- **Response** (`201 Created`): `ResumeOptimizationRead`
  ```json
  {
    "id": "opt_123",
    "candidate_profile_id": "cand_123",
    "job_id": "job_123",
    "optimized_summary": "Results-driven Software Engineer with extensive experience in React & FastAPI...",
    "optimized_skills": ["React", "TypeScript", "FastAPI"],
    "optimized_experience": ["Developed scalable web applications"],
    "keyword_plan": ["React", "TypeScript", "Tailwind"],
    "optimization_notes": ["Re-ordered projects to prioritize web app work"]
  }
  ```

---

## 7. Resume Critic Review

### Review Resume Optimization Draft
- **Method**: `POST`
- **Endpoint**: `/api/v1/resume-optimizations/{optimization_id}/review`
- **Query Parameters**:
  - `force` (boolean, default: `false`)
- **Response** (`201 Created`): `ResumeCriticReviewRead`
  ```json
  {
    "id": "rev_123",
    "resume_optimization_id": "opt_123",
    "overall_status": "PASS",
    "ats_score": 90,
    "grammar_score": 95,
    "readability_score": 92,
    "keyword_score": 88,
    "hallucination_score": 100,
    "critic_comments": ["Resume looks well structured and targeted."],
    "revision_requests": []
  }
  ```

---

## 8. Resume Generation & Downloads

### Compile Resume Files
- **Method**: `POST`
- **Endpoint**: `/api/v1/resume-optimizations/{optimization_id}/generate`
- **Request Body**:
  ```json
  { "template": "modern" }
  ```
- **Response** (`201 Created`): `GeneratedResumeRead`
  ```json
  {
    "id": "gen_123",
    "resume_optimization_id": "opt_123",
    "docx_path": "datatailored_resumes/resume_123.docx",
    "pdf_path": "datatailored_resumes/resume_123.pdf",
    "template_name": "modern"
  }
  ```

### Download DOCX File
- **Method**: `GET`
- **Endpoint**: `/api/v1/generated-resumes/{generated_id}/download/docx`
- **Response**: File download stream (`application/vnd.openxmlformats-officedocument.wordprocessingml.document`).

### Download PDF File
- **Method**: `GET`
- **Endpoint**: `/api/v1/generated-resumes/{generated_id}/download/pdf`
- **Response**: File download stream (`application/pdf`).

---

## 9. Planner Agent

### Execute End-to-End Workflow
- **Method**: `POST`
- **Endpoint**: `/api/v1/planner/run`
- **Request Body**:
  ```json
  {
    "candidate_id": "cand_123",
    "job_id": "job_123",
    "create_application": true,
    "application_status": "Applied"
  }
  ```
- **Response** (`200 OK`):
  ```json
  {
    "status": "SUCCESS",
    "workflow_id": "wf_123",
    "generated_resume_id": "gen_123",
    "review_id": "rev_123",
    "application_id": "app_123",
    "steps": [
      { "node": "Candidate", "status": "SUCCESS", "duration_ms": 45 },
      { "node": "JobAnalysis", "status": "SUCCESS", "duration_ms": 1200 }
    ],
    "errors": []
  }
  ```

### List Executions
- **Method**: `GET`
- **Endpoint**: `/api/v1/planner/executions`
- **Response** (`200 OK`): `Array<PlannerExecutionRead>`

---

## 10. Application Tracker

### List Applications
- **Method**: `GET`
- **Endpoint**: `/api/v1/applications`
- **Response** (`200 OK`): `Array<ApplicationRead>`

### Application Analytics
- **Method**: `GET`
- **Endpoint**: `/api/v1/applications/analytics`
- **Response** (`200 OK`):
  ```json
  {
    "total": 10,
    "applied": 4,
    "shortlisted": 2,
    "interviews": 2,
    "offers": 1,
    "rejected": 1,
    "acceptance_rate": 10.0,
    "interview_rate": 20.0
  }
  ```

### Create Application
- **Method**: `POST`
- **Endpoint**: `/api/v1/applications`
- **Response** (`201 Created`): `ApplicationRead`

### Update Application
- **Method**: `PATCH`
- **Endpoint**: `/api/v1/applications/{id}`
- **Response** (`200 OK`): `ApplicationRead`

### Delete Application
- **Method**: `DELETE`
- **Endpoint**: `/api/v1/applications/{id}`
- **Response** (`204 No Content`)
