# AgentHire 🚀
> **Autonomous Multi-Agent Job Application & Resume Optimization Platform**

AgentHire is an end-to-end, production-grade AI platform designed to automate and optimize the job application lifecycle. Powered by a **LangGraph** multi-agent orchestration architecture, **FastAPI**, **React 19**, and **Tailwind CSS**, AgentHire parses candidate resumes, scrapes job postings, analyzes job descriptions, computes multi-dimensional ATS match scores, tailors resumes per role, conducts AI critic quality reviews, compiles downloadable DOCX/PDF resumes, and tracks applications in a real-time analytics dashboard.

---

## 📚 Documentation Quick Links

- 📐 **[Architecture Diagrams (DIAGRAMS.md)](file:///c:/Users/abhir/OneDrive/Desktop/resume_builder/DIAGRAMS.md)**
- 🏗️ **[System Architecture Details (ARCHITECTURE.md)](file:///c:/Users/abhir/OneDrive/Desktop/resume_builder/ARCHITECTURE.md)**
- 📖 **[API Reference (API_DOCUMENTATION.md)](file:///c:/Users/abhir/OneDrive/Desktop/resume_builder/API_DOCUMENTATION.md)**
- 🗄️ **[Database Schema & ERD (DATABASE.md)](file:///c:/Users/abhir/OneDrive/Desktop/resume_builder/DATABASE.md)**
- 💻 **[Developer Setup Guide (DEVELOPER_GUIDE.md)](file:///c:/Users/abhir/OneDrive/Desktop/resume_builder/DEVELOPER_GUIDE.md)**

---

## 📌 Problem Statement

Job seekers face significant hurdles in today's competitive market:
1. **Manual Customization Overhead**: Tailoring resumes for dozens of job applications is tedious and time-consuming.
2. **Opaque ATS Filtering**: Applicant Tracking Systems (ATS) reject up to 75% of resumes due to missing keywords, non-standard formatting, or poor skill alignment.
3. **Lack of Objective Quality Control**: Applicants rarely receive constructive feedback on why their resume fails ATS screeners before submission.
4. **Disjointed Tracking**: Managing applied roles, recruiters, interview dates, and tailored resume versions across spreadsheets is error-prone.

---

## 💡 Solution

AgentHire solves this by combining specialized AI micro-services with a **LangGraph StateGraph Planner Agent**:
- **Automated Resume Parsing**: Extracts structured candidate profiles from raw PDF uploads.
- **Job Scraping & JD Analysis**: Aggregates job postings and parses required skills, preferred qualifications, and keywords using LLMs.
- **ATS Scoring Engine**: Evaluates candidate-job compatibility across Skill Match, Keyword Match, Experience Match, and Education Match.
- **Tailored Resume Generator**: Re-orders projects, highlights role-relevant achievements, and generates optimized summaries.
- **AI Resume Critic**: An independent evaluator that scores grammar, readability, keyword coverage, and hallucination safety before generating output files.
- **End-to-End Orchestration**: A single-click workflow that coordinates all nodes sequentially with retry logic and state persistence.

---

## ✨ Key Features

- 📄 **PDF Resume Parsing**: Auto-extracts skills, experience, education, projects, achievements, and links.
- 🔍 **Job Board Scraping**: Collects job listings by keywords and location from supported job boards.
- 🎯 **Deep JD Analysis**: Structuring required/preferred skills, technologies, soft skills, responsibilities, and seniority.
- 📊 **Multi-Dimensional ATS Scoring**: Calculates weighted overall score (0-100%) and categorizes missing vs. matching skills.
- ✍️ **Resume Optimization**: Re-summarizes and aligns candidate bullet points specifically for target roles.
- 🕵️ **Independent AI Critic**: Reviews optimized content for readability, grammar, ATS compatibility, and factual consistency.
- 📥 **Export to DOCX & PDF**: Generates formatted, ATS-compliant resume documents.
- 📌 **Application Tracker**: Kanban-style application manager with recruiter info, follow-up dates, notes, and analytics.
- 🤖 **LangGraph Planner Pipeline**: Automated execution engine with node duration logging and step retries.
- 📊 **Real-time SaaS Dashboard**: Key metric cards, trend charts, score distributions, and activity feeds.

---

## 🤖 AI Agents & Multi-Agent Architecture

```mermaid
graph TD
    User([User / API Request]) --> Planner[LangGraph Planner Agent]
    
    subgraph Multi-Agent Pipeline
        Planner --> Node1[1. Candidate Node]
        Planner --> Node2[2. Job Analysis Node]
        Planner --> Node3[3. ATS Analysis Node]
        Planner --> Node4[4. Resume Optimization Node]
        Planner --> Node5[5. Resume Critic Node]
        Planner --> Node6[6. Resume Generator Node]
        Planner --> Node7[7. Application Tracker Node]
    end

    Node1 --> DB[(Database)]
    Node2 --> Groq[Groq / LLM Service]
    Node3 --> Groq
    Node4 --> Groq
    Node5 --> Groq
    Node6 --> DocxEngine[DOCX / PDF Engine]
    Node7 --> DB
```

For full sequence, state diagram, and component diagrams, see **[DIAGRAMS.md](file:///c:/Users/abhir/OneDrive/Desktop/resume_builder/DIAGRAMS.md)**.

---

## 🛠️ Tech Stack

### **Backend**
- **Framework**: FastAPI 0.115.6 (Python 3.11)
- **Agent Orchestration**: LangGraph 0.2.45
- **LLM Integration**: Groq API (`llama-3.3-70b-versatile`)
- **Database & ORM**: SQLite / PostgreSQL with SQLAlchemy 2.0 & Alembic 1.14
- **PDF & Document Processing**: `pdfplumber`, `python-docx`
- **Web Scraping**: BeautifulSoup4, `requests`

### **Frontend**
- **Framework**: React 19 + TypeScript + Vite
- **Styling**: Tailwind CSS + shadcn/ui components + Framer Motion
- **State & Data Fetching**: TanStack Query (React Query v5) + Axios
- **Charts**: Recharts
- **Icons**: Lucide Icons

---

## 📁 Folder Structure

```
resume_builder/
├── app/                        # FastAPI Backend Application
│   ├── api/v1/                 # REST API Routers
│   ├── core/                   # Configuration & Logging
│   ├── db/                     # Database Session & Initialization
│   ├── models/                 # SQLAlchemy Database Models
│   ├── planner/                # LangGraph StateGraph Execution Pipeline
│   ├── schemas/                # Pydantic Schemas (Request / Response Validation)
│   └── services/               # Core Business Logic Layer
├── frontend/                   # React 19 + Vite Frontend Application
│   ├── public/
│   ├── src/
│   │   ├── components/         # UI Components, Cards, Layouts, Navigation
│   │   ├── context/            # Theme & Context Providers
│   │   ├── hooks/              # TanStack Query Custom Hooks
│   │   ├── pages/              # 11 Connected Dashboard & Workflow Pages
│   │   ├── services/           # Axios API Service Layer
│   │   └── types/              # TypeScript Types & Interfaces
│   ├── Dockerfile              # Multi-stage Frontend Docker Build
│   ├── nginx.conf              # Production Nginx Config with Reverse Proxy
│   └── vite.config.ts          # Vite Configuration with API Proxy
├── scripts/                    # Production Shell & Startup Scripts
│   └── start-backend.sh
├── Dockerfile                  # Production Backend Dockerfile
├── docker-compose.yml          # Production Container Orchestration
├── requirements.txt            # Python Dependencies
├── alembic.ini                 # Database Migration Configuration
└── README.md
```

---

## 💻 Local Development Setup

### Prerequisites
- Python 3.11+
- Node.js 20+
- Git

### 1. Backend Setup
```bash
# Clone the repository
git clone https://github.com/Abhiram4957/AI-job-search---resume-builder.git
cd resume_builder

# Create virtual environment
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate

# Install dependencies
pip install -r requirements.txt

# Configure environment variables
cp .env.example .env

# Run FastAPI dev server
uvicorn app.main:app --reload --port 8000
```
Backend API will be accessible at `http://127.0.0.1:8000` (Docs: `http://127.0.0.1:8000/docs`).

### 2. Frontend Setup
```bash
cd frontend

# Install node dependencies
npm install

# Start Vite dev server
npm run dev
```
Frontend UI will be accessible at `http://localhost:5173`.

---

## 🐳 Docker Deployment

To launch the complete application stack (Backend + Frontend + Nginx Proxy) with health checks:

```bash
# Build and start all services in detached mode
docker compose up -d --build

# View container logs
docker compose logs -f

# Check container health
docker compose ps
```
- **Web UI**: `http://localhost`
- **Backend API**: `http://localhost:8000`

---

## 🔑 Environment Variables

| Variable | Description | Default |
| :--- | :--- | :--- |
| `DATABASE_URL` | SQLAlchemy Connection URL | `sqlite:///./data/agenthire.db` |
| `CORS_ORIGINS` | Permitted browser origins | `http://localhost,http://localhost:3000,http://localhost:5173` |
| `LOG_LEVEL` | Python logging level (`INFO`, `DEBUG`) | `INFO` |
| `GROQ_API_KEY` | Groq API key for LLM operations | *(Optional for dev, required for LLM services)* |
| `GROQ_MODEL` | LLM model identifier | `llama-3.3-70b-versatile` |

---

## 📜 License

Distributed under the MIT License. See `LICENSE` for more information.
