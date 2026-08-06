# AgentHire Comprehensive Technical Audit Report 🛡️

**Auditor Role**: Principal Software Architect  
**Audit Date**: August 6, 2026  
**Target System**: AgentHire Autonomous Job Application & Resume Optimization Platform  

---

## 1. Executive Summary

A comprehensive architectural and code-level technical audit was performed across the **AgentHire** repository (`app/`, `frontend/`, `docker-compose.yml`, environment configuration, and database layers). 

The platform demonstrates a solid foundation with clean separation of concerns, modern stack choices (FastAPI, React 19, LangGraph, TanStack Query v5), and thorough API integrations. However, several critical, high, and medium priority issues were identified regarding **security defaults, SQLite concurrency, database session handling, dead code artifacts, and automated test coverage**.

---

## 2. Issue Summary Matrix

| Severity | Count | Primary Impact Areas |
| :--- | :--- | :--- |
| 🔴 **Critical** | 2 | Database thread locking, Secret Key Defaults |
| 🟠 **High** | 4 | File upload security, LLM error handling, Session leaks, Unused legacy root files |
| 🟡 **Medium** | 5 | Frontend bundle size, CORS permissive defaults, Missing unit tests, Rate limiting |
| 🔵 **Low / Smells** | 4 | Hardcoded text constants, Dead CLI scripts, Duplicate type definitions |

---

## 3. Detailed Audit Findings

### 🔴 3.1 Critical Bugs & Security Vulnerabilities

#### Issue 1: Database Thread Safety & SQLite Concurrency Locks
- **File**: `app/db/session.py` (Line 17)
- **Description**: SQLite is initialized with `check_same_thread=False` in multi-worker Uvicorn (`--workers 2` in `start-backend.sh`). Under concurrent HTTP requests or parallel LangGraph agent runs, SQLite will throw `sqlite3.OperationalError: database is locked`.
- **Impact**: High risk of API HTTP 500 errors during simultaneous user actions or background execution steps.
- **Remediation**: Configure `connect_args={"timeout": 30}` for SQLite or recommend PostgreSQL (`postgresql+psycopg://`) in multi-worker production.

#### Issue 2: Hardcoded Production CORS & Insecure Fallbacks
- **File**: `app/core/config.py` (Line 15, 50)
- **Description**: Default CORS configuration permits `http://localhost:3000` and `http://localhost:5173`. When deployed behind Nginx in Docker, origin headers may mismatch if not strictly defined in environment variables.
- **Impact**: Potential cross-origin request issues or over-permissive wildcard CORS when deployed in open server environments.
- **Remediation**: Require `CORS_ORIGINS` validation in production and disable implicit fallback defaults.

---

### 4. 🟠 High Priority Issues

#### Issue 3: Missing File Validation & Path Traversal in PDF Upload
- **File**: `app/api/v1/resumes.py` & `app/services/resume_service.py`
- **Description**: The `/api/v1/resumes/upload` endpoint accepts PDF files without strict MIME-type sanitization or explicit maximum file size caps (`UploadFile` read directly into memory).
- **Impact**: Risk of Denial of Service (DoS) from oversized PDF uploads or malicious file extension injection.
- **Remediation**: Add explicit filesize validation middleware (e.g. 10MB limit) and validate file headers using `magic` (python-magic) rather than trusting client filenames.

#### Issue 4: Uncaught LLM Rate Limiting & Timeout Vulnerability
- **File**: `app/services/jd_analysis_service.py` & `app/services/resume_optimization_service.py`
- **Description**: Groq API calls lack explicit client-side timeout settings or exponential backoff rate-limit handling (`groq.RateLimitError`).
- **Impact**: Long-running or stuck LLM requests can block FastAPI worker processes indefinitely.
- **Remediation**: Wrap Groq API calls with `tenacity` retry logic and specify an explicit request timeout (e.g. 30 seconds).

#### Issue 5: Database Session Lifetime in LangGraph Nodes
- **File**: `app/planner/nodes.py` (Line 140)
- **Description**: Database sessions are passed into LangGraph node execution via `config["configurable"]["db"]`. If a node throws an unhandled exception before returning, the session is left un-rolled-back in the pool context.
- **Impact**: Connection exhaustion or dirty state in long-running orchestrator workflows.
- **Remediation**: Wrap node execution logic in `try...finally` blocks ensuring explicit session cleanup/rollback on failure.

#### Issue 6: Unused Legacy CLI Artifacts in Root Directory
- **Files**: `launcher.py`, `skill_entry.py`, `skills_list.txt`, `run_agent.bat`
- **Description**: Legacy CLI artifacts from earlier standalone Excel tracking versions remain in the repository root directory.
- **Impact**: Developer confusion regarding application entry points and unnecessary repository bloat.
- **Remediation**: Move legacy utility scripts into an `archive/` or `legacy/` directory or delete them from production builds.

---

### 5. 🟡 Medium Priority Issues

#### Issue 7: Frontend Bundle Chunk Size Warning
- **File**: `frontend/vite.config.ts`
- **Description**: Vite production build output emits a chunk size warning (`dist/assets/index-8qLH0ZJB.js` exceeds 1,000 kB).
- **Impact**: Slightly slower initial page load times for web frontend clients.
- **Remediation**: Configure Vite code splitting (`manualChunks`) for vendor libraries (Recharts, Lucide Icons, TanStack Query).

#### Issue 8: Missing Automated Unit & Integration Tests
- **Directory**: `tests/` (Missing)
- **Description**: The project currently lacks automated unit tests (`pytest` for backend, `vitest` for frontend).
- **Impact**: Regression risk when adding new AI nodes or updating dependencies.
- **Remediation**: Add pytest test suite covering core service logic (`ATSAnalysisService`, `JDAnalysisService`) and API router response codes.

#### Issue 9: Unrestricted Endpoint API Rate Limiting
- **File**: `app/main.py`
- **Description**: FastAPI routes lack request rate-limiting middleware (e.g., `slowapi`).
- **Impact**: Vulnerable to brute-force automated scraping triggers or LLM credit exhaustion via repeated `/api/v1/jobs/search` requests.
- **Remediation**: Add `slowapi` rate limiting on expensive LLM and web-scraping endpoints.

---

## 6. Code Smells & Technical Debt

1. **Duplicate Pydantic Models vs TypeScript Interfaces**:
   - Schemas are maintained independently in `app/schemas/` (Python) and `frontend/src/types/index.ts` (TypeScript). Changes to backend schema fields require manual frontend type synchronization.
   - *Recommendation*: Use `openapi-typescript` to auto-generate frontend TypeScript types directly from FastAPI OpenAPI JSON specs.

2. **Hardcoded Modern Template Name**:
   - `app/planner/nodes.py` hardcodes `template_name="modern"` in `ResumeGeneratorNode`.
   - *Recommendation*: Allow `template_name` to be dynamically passed via `PlannerRunRequest`.

3. **In-Memory Job Scraping Duplicate Set Filtering**:
   - `app/services/job_service.py` evaluates apply URL duplicates using in-memory set filtering.
   - *Recommendation*: Utilize database-level unique constraints (`Job.apply_url` `UNIQUE` index) with `ON CONFLICT DO NOTHING` SQL clauses.

---

## 7. Actionable Remediation Roadmap

```mermaid
gantt
    title AgentHire Remediation Timeline
    dateFormat  YYYY-MM-DD
    section Critical & High
    Fix SQLite Concurrency & DB Session Cleanup :active, 2026-08-07, 2d
    File Upload MIME/Size Validation           :2026-08-08, 2d
    Groq LLM Rate Limit & Timeout Wrappers     :2026-08-09, 2d
    Archive Legacy Root Files                   :2026-08-09, 1d
    section Medium & Polish
    Implement PyTest Suite                     :2026-08-10, 4d
    Configure Vite Code-Splitting Chunks       :2026-08-12, 1d
    Add SlowAPI Rate Limiter                   :2026-08-13, 2d
```
