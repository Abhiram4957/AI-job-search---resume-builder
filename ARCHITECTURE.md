# AgentHire Architecture Documentation 🏗️

This document details the architectural design, component interactions, data flow, database schemas, and multi-agent pipeline of the **AgentHire** platform.

---

## 1. Overall System Architecture

AgentHire follows a decoupled, service-oriented architecture (SOA) with a centralized **LangGraph Multi-Agent Orchestrator**:

```mermaid
graph TB
    subgraph Client Layer
        WebUI[React 19 + Vite SPA]
    │

    subgraph Gateway / Reverse Proxy
        Nginx[Nginx Web Server]
    end

    subgraph Backend Layer (FastAPI 0.115)
        API[FastAPI Routers]
        Planner[LangGraph StateGraph Planner]
        Services[Service Layer]
    end

    subgraph AI / LLM Integration
        Groq[Groq API / Llama-3.3-70b]
    end

    subgraph Persistence Layer
        DB[(SQLite / PostgreSQL DB)]
        Filesystem[(PDF / DOCX File Storage)]
    end

    WebUI -->|HTTP / REST| Nginx
    Nginx -->|Proxy /api/| API
    API --> Services
    API --> Planner
    Planner --> Services
    Services --> Groq
    Services --> DB
    Services --> Filesystem
```

---

## 2. Backend Architecture

The backend is built with **FastAPI** using clean architecture principles:

- **Routers (`app/api/v1/`)**: Handles HTTP request parsing, query parameter validation, and status code mapping.
- **Service Layer (`app/services/`)**: Implements pure business logic, database transactions, LLM prompt formatting, parsing, and document generation.
- **Data Models (`app/models/`)**: SQLAlchemy declarative ORM models.
- **Schemas (`app/schemas/`)**: Pydantic v2 schemas validating payload inputs and response outputs.
- **Database Session (`app/db/session.py`)**: Manages connection pooling, transactions, and session injection via FastAPI `Depends(get_db)`.

```
app/
├── api/v1/          # Controller / REST endpoints
├── core/            # App config & logging
├── db/              # SQLAlchemy engine & session factory
├── models/          # Relational DB entities
├── planner/         # LangGraph workflow orchestration
├── schemas/         # Input/Output DTO schemas
└── services/        # Domain business logic
```

---

## 3. Frontend Architecture

The frontend is built with **React 19**, **Vite**, **TypeScript**, and **Tailwind CSS**:

```
frontend/src/
├── components/
│   ├── layout/      # ProtectedLayout, Sidebar, Navbar
│   └── ui/          # Button, Card, Badge, Table, Modal, Skeleton, StatCard
├── context/         # ThemeContext (Light/Dark mode)
├── hooks/           # useApi.ts (TanStack Query hooks)
├── pages/           # Dashboard, Upload, Profile, Jobs, ATS, Optimization, Reviews, Applications, Planner, Settings
├── services/        # api.ts & apiClient.ts (Axios REST calls)
└── types/           # index.ts (TypeScript data models)
```

- **Data Fetching Layer**: Powered by **TanStack Query (v5)** with configurable `staleTime` (30s - 60s) to eliminate unnecessary network re-fetches.
- **API Client**: **Axios** instance configured with response interceptors that unwrap payload data and pass readable error messages to toast notifications.

---

## 4. LangGraph Multi-Agent Architecture

AgentHire orchestrates job application workflows using **LangGraph StateGraph**.

### Execution Pipeline State Schema (`PlannerState`)
```python
class PlannerState(TypedDict):
    workflow_id: str
    candidate_id: str
    job_id: str
    candidate_profile: dict | None
    job: dict | None
    job_analysis: dict | None
    ats_analysis: dict | None
    resume_optimization: dict | None
    resume_review: dict | None
    generated_resume: dict | None
    current_step: str
    execution_status: Literal["RUNNING", "SUCCESS", "REVISION_REQUIRED", "FAILED"]
    execution_log: list[dict]
    errors: list[str]
    started_at: str
    completed_at: str | None
```

### Node Execution Sequence & Decision Tree

```mermaid
flowchart TD
    Start([Start Workflow]) --> CandidateNode[1. Candidate Profile Node]
    CandidateNode --> JobNode[2. Job Node]
    JobNode --> JobAnalysisNode[3. Job Analysis Node]
    JobAnalysisNode --> ATSNode[4. ATS Analysis Node]
    ATSNode --> OptNode[5. Resume Optimization Node]
    OptNode --> CriticNode[6. Resume Critic Node]
    
    CriticNode --> Decision{Critic Status?}
    Decision -->|PASS| GenNode[7. Resume Generator Node]
    Decision -->|REVISION_REQUIRED| RevisionNode[8. Revision Handling]
    
    RevisionNode --> OptNode
    GenNode --> AppNode[9. Application Tracker Node]
    AppNode --> End([Workflow Complete])
```

---

## 5. Agent Communication Protocol

Agents and nodes communicate via shared, immutable `PlannerState` snapshots:
1. Every node receives the current `PlannerState` dictionary.
2. The node executes its domain task (e.g. calling `ATSAnalysisService` or `ResumeOptimizationService`).
3. The node updates its respective key in `PlannerState` and appends an execution log entry (`ExecutionStepLog` containing node name, status, duration in ms, and retry count).
4. `PlannerExecutionService` persists state updates to the database (`PlannerExecution` and `PlannerStepExecution` tables) after every step.

---

## 6. Database Design Overview

The persistence layer uses a normalized relational database schema:

```
[CandidateProfile] ──< [ATSAnalysis] >── [JobAnalysis] ── [Job]
       │                    │
       └──< [Application] >─┴──< [ResumeOptimization]
                 │                      │
                 └──< [GeneratedResume] └──< [ResumeCriticReview]
```

See **[`DATABASE.md`](file:///c:/Users/abhir/OneDrive/Desktop/resume_builder/DATABASE.md)** for full table definitions, columns, and foreign key relationships.

---

## 7. Service Layer & Separation of Concerns

Each core capability is encapsulated inside an independent service class:
- `CandidateService`: Manages candidate resume uploads and text extraction.
- `JobService`: Handles job insertion and board scraping.
- `JDAnalysisService`: Invokes LLM prompts to extract structured job requirements.
- `ATSAnalysisService`: Calculates matching/missing skills and computes weighted compatibility scores.
- `ResumeOptimizationService`: Generates tailored summary and re-orders experience bullets.
- `ResumeCriticService`: Evaluates draft quality and identifies missing keywords/skills.
- `ResumeGeneratorService`: Compiles tailored `.docx` and `.pdf` files.
- `ApplicationTrackerService`: Manages CRUD lifecycle for job applications and provides analytics metrics.
- `PlannerExecutionService`: Tracks execution steps and node timing metrics.
