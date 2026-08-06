# AgentHire System Architecture & Flow Diagrams 📐

This document provides visual diagrams for the **AgentHire** project, covering overall system architecture, backend clean design, component layouts, LangGraph workflow execution, data processing pipelines, entity-relationships, and deployment topologies.

---

## 1. Overall System Architecture

```mermaid
graph TB
    subgraph Client ["Client Layer"]
        Browser["React 19 + TypeScript SPA"]
    end

    subgraph Gateway ["Reverse Proxy / Gateway Layer"]
        Nginx["Nginx Web Server (Port 80)"]
    end

    subgraph Backend ["FastAPI Backend Layer (Port 8000)"]
        API["FastAPI REST API Routers"]
        Middleware["CORS & Request Interceptors"]
        Services["Domain Business Logic Services"]
        Planner["LangGraph Multi-Agent Orchestrator"]
    end

    subgraph AI ["External LLM Integration"]
        Groq["Groq API (Llama-3.3-70b)"]
    end

    subgraph Storage ["Persistence & File Storage Layer"]
        DB[("SQLite / PostgreSQL Database")]
        Filesystem[("Local Storage (.pdf / .docx)")]
    end

    Browser -->|HTTP Requests| Nginx
    Nginx -->|Proxy /api/| Middleware
    Middleware --> API
    API --> Services
    API --> Planner
    Planner --> Services
    Services --> Groq
    Services --> DB
    Services --> Filesystem
```

---

## 2. Backend Clean Architecture

```mermaid
graph TD
    subgraph Presentation ["1. Presentation Layer (Routers)"]
        ResumesRouter["resumes.py"]
        JobsRouter["jobs.py"]
        ATSRouter["ats_analysis.py"]
        OptRouter["resume_optimization.py"]
        CriticRouter["resume_critic.py"]
        GenRouter["resume_generator.py"]
        PlannerRouter["planner.py"]
        AppRouter["applications.py"]
    end

    subgraph Schemas ["2. Validation Layer (Pydantic Schemas)"]
        CandidateSchemas["CandidateProfileRead / Create"]
        JobSchemas["JobRead / Search"]
        ATSSchemas["ATSAnalysisRead"]
        OptSchemas["ResumeOptimizationRead"]
        PlannerSchemas["PlannerExecutionRead"]
    end

    subgraph Application ["3. Application / Orchestration Layer"]
        PlannerWorkflow["LangGraph StateGraph Workflow"]
        PlannerNodes["Planner Execution Nodes"]
    end

    subgraph Domain ["4. Domain Service Layer"]
        CandidateService["CandidateService"]
        JobService["JobService"]
        JDAnalysisService["JDAnalysisService"]
        ATSAnalysisService["ATSAnalysisService"]
        ResumeOptService["ResumeOptimizationService"]
        ResumeCriticService["ResumeCriticService"]
        ResumeGenService["ResumeGeneratorService"]
        AppTrackerService["ApplicationTrackerService"]
    end

    subgraph Infrastructure ["5. Infrastructure & Persistence Layer"]
        SQLAlchemyORM["SQLAlchemy ORM Models"]
        SQLiteDB[("SQLite Database")]
        PDFEngine["pdfplumber PDF Parser"]
        DocxEngine["python-docx Compiler"]
    end

    Presentation --> Schemas
    Presentation --> Application
    Presentation --> Domain
    Application --> Domain
    Domain --> Infrastructure
    Infrastructure --> SQLAlchemyORM
    SQLAlchemyORM --> SQLiteDB
```

---

## 3. Frontend Component Architecture

```mermaid
graph TD
    subgraph AppRoot ["Application Root"]
        App["App.tsx"]
        ThemeProvider["ThemeProvider (ThemeContext)"]
        QueryProvider["QueryClientProvider (TanStack Query)"]
    end

    subgraph Navigation ["Layout & Navigation"]
        ProtectedLayout["ProtectedLayout.tsx"]
        Sidebar["Sidebar.tsx"]
        TopNavbar["TopNavbar.tsx"]
    end

    subgraph Pages ["Dashboard & Workflow Pages"]
        DashPage["DashboardPage"]
        UploadPage["ResumeUploadPage"]
        ProfilePage["CandidateProfilePage"]
        JobsPage["JobsPage"]
        ATSPage["ATSAnalysisPage"]
        OptPage["ResumeOptimizationPage"]
        ReviewsPage["ResumeReviewsPage"]
        GenPage["GeneratedResumesPage"]
        AppsPage["ApplicationsPage"]
        PlannerPage["PlannerHistoryPage"]
        SettingsPage["SettingsPage"]
    end

    subgraph SharedComponents ["Shared UI Components"]
        CardComp["Card / CardHeader"]
        ButtonComp["Button"]
        BadgeComp["Badge"]
        ModalComp["Modal"]
        StatCardComp["StatCard"]
        EmptyStateComp["EmptyState"]
        SkeletonComp["Skeleton"]
    end

    subgraph DataLayer ["Data & API Hooks"]
        UseApiHooks["useApi.ts (Custom React Query Hooks)"]
        ApiService["api.ts (Axios Endpoints)"]
        ApiClient["apiClient.ts (Axios Interceptors)"]
    end

    App --> ThemeProvider
    ThemeProvider --> QueryProvider
    QueryProvider --> ProtectedLayout
    ProtectedLayout --> Sidebar
    ProtectedLayout --> TopNavbar
    ProtectedLayout --> Pages
    Pages --> SharedComponents
    Pages --> UseApiHooks
    UseApiHooks --> ApiService
    ApiService --> ApiClient
```

---

## 4. LangGraph Planner Workflow

```mermaid
flowchart TD
    Start(["Start LangGraph Run"]) --> CandidateNode["1. Candidate Node<br/>(Load Profile)"]
    CandidateNode --> JobNode["2. Job Node<br/>(Load Target Role)"]
    JobNode --> AnalysisNode["3. Job Analysis Node<br/>(Extract Requirements)"]
    AnalysisNode --> ATSNode["4. ATS Analysis Node<br/>(Compute Compatibility)"]
    ATSNode --> OptNode["5. Resume Optimization Node<br/>(Tailor Content)"]
    OptNode --> CriticNode["6. Resume Critic Node<br/>(Evaluate Quality)"]

    CriticNode --> CheckStatus{"Status Check<br/>PASS or REVISION?"}
    
    CheckStatus -->|"PASS"| GenNode["7. Resume Generator Node<br/>(Compile DOCX/PDF)"]
    CheckStatus -->|"REVISION_REQUIRED"| RevisionNode["8. Handle Revision<br/>(Refine Prompt)"]
    RevisionNode --> OptNode

    GenNode --> AppNode["9. Application Tracker Node<br/>(Log Application)"]
    AppNode --> EndState(["Workflow Complete"])
```

---

## 5. Resume Processing Pipeline

```mermaid
sequenceDiagram
    autonumber
    actor User as Job Seeker
    participant UI as ResumeUploadPage (React)
    participant API as FastAPI Router (/resumes/upload)
    participant Service as CandidateService
    participant PDF as pdfplumber Engine
    participant DB as SQLite Database

    User->>UI: Select PDF Resume File
    UI->>API: POST /api/v1/resumes/upload (FormData)
    API->>Service: process_resume_upload(file)
    Service->>PDF: extract_text(pdf_file)
    PDF-->>Service: Raw Text Content
    Service->>Service: parse_sections(raw_text)<br/>(Skills, Experience, Education)
    Service->>DB: Save CandidateProfile record
    DB-->>Service: Saved Record
    Service-->>API: CandidateProfileRead Object
    API-->>UI: HTTP 201 Created
    UI-->>User: Redirect to Candidate Profile Dashboard
```

---

## 6. ATS Analysis Flow

```mermaid
flowchart LR
    subgraph Inputs ["Input Data Sources"]
        Candidate["Candidate Profile<br/>(Skills, Experience, Education)"]
        JobAnalysis["Job Analysis<br/>(Required Skills, Keywords)"]
    end

    subgraph Engine ["ATS Analysis Engine"]
        SkillComp["Skill Matcher<br/>(Overlap % calculation)"]
        KeyComp["Keyword Density Evaluator<br/>(Target keyword check)"]
        EduComp["Education Aligner<br/>(Degree qualification check)"]
        ExpComp["Experience Evaluator<br/>(Role relevance check)"]
        
        WeightedSum["Weighted Aggregator<br/>Overall Score (0-100%)"]
    end

    subgraph Outputs ["Analysis Output"]
        ScoreGauge["Overall & Metric Scores"]
        SkillCategorizer["Matching vs Missing Skills"]
        Feedback["Strengths & Weaknesses"]
    end

    Candidate --> Engine
    JobAnalysis --> Engine
    Engine --> SkillComp
    Engine --> KeyComp
    Engine --> EduComp
    Engine --> ExpComp
    SkillComp --> WeightedSum
    KeyComp --> WeightedSum
    EduComp --> WeightedSum
    ExpComp --> WeightedSum
    WeightedSum --> Outputs
```

---

## 7. Resume Optimization Flow

```mermaid
sequenceDiagram
    autonumber
    actor User as User / Planner
    participant API as FastAPI Router
    participant OptService as ResumeOptimizationService
    participant Groq as Groq LLM (Llama-3.3-70b)
    participant Critic as ResumeCriticService
    participant DB as SQLite DB

    User->>API: POST /api/v1/jobs/{job_id}/optimize-resume
    API->>OptService: optimize_resume(candidate_id, job_id)
    OptService->>Groq: Generate Tailored Summary & Bullet Points
    Groq-->>OptService: Return Tailored Draft JSON
    OptService->>DB: Save ResumeOptimization record
    OptService->>Critic: review_optimization(optimization_id)
    Critic->>Groq: Evaluate Grammar, Readability, Keyword Match
    Groq-->>Critic: Return Scores & PASS/REVISION status
    Critic->>DB: Save ResumeCriticReview record
    OptService-->>API: Optimization + Critic Review Result
    API-->>User: HTTP 201 Created with Analysis Data
```

---

## 8. Planner Execution Flow

```mermaid
stateDiagram-v2
    [*] --> Idle
    Idle --> Initializing : POST /api/v1/planner/run
    Initializing --> Step_Candidate : Load Candidate Profile
    Step_Candidate --> Step_JobAnalysis : Extract Job Requirements
    Step_JobAnalysis --> Step_ATSAnalysis : Calculate ATS Compatibility
    Step_ATSAnalysis --> Step_Optimization : Tailor Resume Content
    Step_Optimization --> Step_CriticReview : Review Quality Draft
    
    state Step_CriticReview <<choice>>
    Step_CriticReview --> Step_Generator : PASS Status
    Step_CriticReview --> Step_Optimization : REVISION_REQUIRED Status

    Step_Generator --> Step_AppTracker : Compile DOCX / PDF
    Step_AppTracker --> Completed : Application Created
    Completed --> [*]
```

---

## 9. Database ER Diagram

```mermaid
erDiagram
    candidate_profiles ||--o{ ats_analyses : "evaluated"
    jobs ||--o{ job_analyses : "analyzed"
    job_analyses ||--o{ ats_analyses : "matched"
    candidate_profiles ||--o{ resume_optimizations : "optimized"
    jobs ||--o{ resume_optimizations : "targeted"
    ats_analyses ||--o{ resume_optimizations : "informs"
    resume_optimizations ||--o{ resume_critic_reviews : "evaluated_by"
    resume_optimizations ||--o{ generated_resumes : "compiled_to"
    candidate_profiles ||--o{ applications : "owns"
    jobs ||--o{ applications : "submitted_to"
    generated_resumes ||--o| applications : "attached_to"
    planner_executions ||--o{ planner_step_executions : "contains_steps"

    candidate_profiles {
        string id PK
        string full_name
        string email
        json skills_json
        json experience_json
    }

    jobs {
        string id PK
        string title
        string company
        string apply_url
    }

    job_analyses {
        string id PK
        string job_id FK
        json required_skills_json
        json keywords_json
    }

    ats_analyses {
        string id PK
        string candidate_profile_id FK
        string job_analysis_id FK
        int overall_score
    }

    resume_optimizations {
        string id PK
        string candidate_profile_id FK
        string job_id FK
        text optimized_summary
    }

    applications {
        string id PK
        string candidate_id FK
        string job_id FK
        string application_status
    }
```

---

## 10. Docker Deployment Architecture

```mermaid
graph TB
    subgraph Host ["Host Server / Local Machine"]
        subgraph DockerCompose ["Docker Compose Stack"]
            subgraph FrontendContainer ["agenthire-frontend (Port 80)"]
                NginxSvc["Nginx Web Server"]
                StaticFiles["React Production Build"]
            end

            subgraph BackendContainer ["agenthire-backend (Port 8000)"]
                UvicornSvc["Uvicorn ASGI Server"]
                FastApp["FastAPI Application"]
                AlembicEngine["Alembic Migrations"]
            end

            subgraph Volumes ["Docker Named Volumes"]
                DataVol[("agenthire_data (/app/data)")]
                LogsVol[("agenthire_logs (/app/logs)")]
                ResumesVol[("agenthire_resumes (/app/datatailored_resumes)")]
            end
        end
    end

    UserClient["Web Browser"] -->|Port 80| NginxSvc
    NginxSvc -->|Serve Static HTML/JS| StaticFiles
    NginxSvc -->|Reverse Proxy /api/| UvicornSvc
    UvicornSvc --> FastApp
    FastApp --> DataVol
    FastApp --> LogsVol
    FastApp --> ResumesVol
```

---

## 11. API Request Flow

```mermaid
sequenceDiagram
    autonumber
    actor Client as Frontend (React Query)
    participant Interceptor as Axios Interceptor (apiClient.ts)
    participant Nginx as Nginx Proxy
    participant FastAPI as FastAPI Router
    participant DB as SQLite DB

    Client->>Interceptor: api.get('/api/v1/dashboard/summary')
    Interceptor->>Interceptor: Inject Bearer Token from localStorage
    Interceptor->>Nginx: HTTP GET /api/v1/dashboard/summary
    Nginx->>FastAPI: Forward Request to Backend:8000
    FastAPI->>DB: Query Dashboard Stats & Charts
    DB-->>FastAPI: Return Raw DB Rows
    FastAPI->>FastAPI: Validate with DashboardSummary Pydantic Schema
    FastAPI-->>Nginx: HTTP 200 OK (JSON Payload)
    Nginx-->>Interceptor: HTTP 200 OK
    Interceptor->>Interceptor: Unwrap response.data
    Interceptor-->>Client: Return Clean TypeScript Object
```

---

## 12. Folder Structure Diagram

```mermaid
graph TD
    Root["resume_builder/"] --> AppDir["app/ (Backend)"]
    Root --> FrontendDir["frontend/ (Frontend)"]
    Root --> ScriptsDir["scripts/"]
    Root --> DockerFile["Dockerfile & docker-compose.yml"]

    AppDir --> API["api/v1/ (Routers)"]
    AppDir --> Core["core/ (Config & Logging)"]
    AppDir --> DB["db/ (SQLAlchemy Session)"]
    AppDir --> Models["models/ (ORM Entities)"]
    AppDir --> Planner["planner/ (LangGraph Nodes)"]
    AppDir --> Schemas["schemas/ (Pydantic Models)"]
    AppDir --> Services["services/ (Domain Logic)"]

    FrontendDir --> Src["src/"]
    FrontendDir --> NginxConf["nginx.conf"]
    FrontendDir --> FrontDocker["Dockerfile"]

    Src --> Components["components/ (UI & Layouts)"]
    Src --> Hooks["hooks/ (useApi.ts)"]
    Src --> Pages["pages/ (11 Dashboards)"]
    Src --> ServicesFE["services/ (Axios Client)"]
    Src --> Types["types/ (TypeScript Specs)"]
```
