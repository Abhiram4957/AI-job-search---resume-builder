# AgentHire Developer Guide 💻

Welcome to the **AgentHire** developer guide! This document provides instructions for setting up your local environment, adding new AI agent nodes, creating new REST endpoints, and understanding how the React frontend interacts with the FastAPI backend.

---

## 1. How to Run the Project Locally

### Prerequisites
- Python 3.11+
- Node.js 20+ & `npm`
- Git

### 1.1 Backend Setup
```bash
# Navigate to project root
cd resume_builder

# Create virtual environment
python -m venv venv

# Activate virtual environment
# On Linux/macOS:
source venv/bin/activate
# On Windows:
venv\Scripts\activate

# Install dependencies
pip install -r requirements.txt

# Create environment file
cp .env.example .env

# Start FastAPI development server
uvicorn app.main:app --reload --port 8000
```
- Interactive API Docs (Swagger): `http://127.0.0.1:8000/docs`
- ReDoc Specs: `http://127.0.0.1:8000/redoc`

### 1.2 Frontend Setup
```bash
# Navigate to frontend folder
cd frontend

# Install node packages
npm install

# Start Vite dev server
npm run dev
```
- Open browser at `http://localhost:5173`.
- Calls starting with `/api/*` are proxied to `http://127.0.0.1:8000/api/*`.

---

## 2. How to Add a New AI Agent Node to the Planner Workflow

AgentHire orchestrates multi-agent tasks using **LangGraph**. To add a new agent node (e.g. an "Interview Prep Agent"):

### Step 1: Define Node Function in `app/planner/nodes.py`
```python
def interview_prep_node(state: PlannerState, config: RunnableConfig) -> dict:
    """Agent node that generates interview questions for the job."""
    db: Session = config["configurable"]["db"]
    job = state.get("job")
    
    start_time = time.time()
    # Call your service logic here...
    questions = InterviewPrepService().generate_questions(job)
    duration = int((time.time() - start_time) * 1000)
    
    log_entry = {
        "node": "InterviewPrep",
        "status": "SUCCESS",
        "duration_ms": duration,
        "error_message": None
    }
    
    return {
        "current_step": "InterviewPrep",
        "execution_log": [*state.get("execution_log", []), log_entry]
    }
```

### Step 2: Add State Keys in `app/planner/state.py`
```python
class PlannerState(TypedDict):
    # Existing fields...
    interview_questions: list[str] | None
```

### Step 3: Register Node in `app/planner/workflow.py`
```python
from app.planner.nodes import interview_prep_node

# Add node to graph
builder.add_node("interview_prep", interview_prep_node)

# Link transition edge
builder.add_edge("resume_generator", "interview_prep")
builder.add_edge("interview_prep", "application_tracker")
```

---

## 3. How to Create a New API Endpoint

### Step 1: Create Router File in `app/api/v1/`
```python
# app/api/v1/interview.py
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from app.db.session import get_db

router = APIRouter(tags=["interview prep"])

@router.get("/api/v1/jobs/{job_id}/interview-questions")
def get_interview_questions(job_id: str, db: Session = Depends(get_db)):
    # Call business service logic
    return {"job_id": job_id, "questions": ["Tell me about a time..."]}
```

### Step 2: Register Router in `app/main.py`
```python
from app.api.v1.interview import router as interview_router

app.include_router(interview_router)
```

---

## 4. How the Frontend Communicates with the Backend

The frontend uses a 3-tier architecture:

1. **Service API (`src/services/api.ts`)**: Encapsulates raw HTTP calls using the Axios `apiClient`.
   ```typescript
   export const interviewService = {
     getQuestions: (jobId: string) => apiClient.get(`/api/v1/jobs/${jobId}/interview-questions`),
   };
   ```

2. **React Query Hook (`src/hooks/useApi.ts`)**: Manages caching, refetching, and state.
   ```typescript
   export const useInterviewQuestions = (jobId: string) =>
     useQuery({
       queryKey: ['interviewQuestions', jobId],
       queryFn: () => interviewService.getQuestions(jobId),
       enabled: !!jobId,
     });
   ```

3. **React Component (`src/pages/InterviewPage.tsx`)**: Consumes the hook for render.
   ```tsx
   const { data, isLoading } = useInterviewQuestions(jobId);
   ```

---

## 5. Coding & Project Conventions

- **Python (Backend)**:
  - Format with standard Python PEP 8 conventions.
  - Strict type hints (`from __future__ import annotations`).
  - Use Pydantic v2 schemas for request validation.
  - Handle exceptions gracefully using FastAPI `HTTPException`.

- **TypeScript / React (Frontend)**:
  - Functional components with explicit `React.FC` types.
  - Modular styling with Tailwind CSS utility classes.
  - Never hardcode mock data or fallback dummy items; render standard empty states using `EmptyState.tsx`.
  - Always handle `isLoading`, `isPending`, and `isError` states.
