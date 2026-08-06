# Changelog 📜

All notable changes to the **AgentHire** project will be documented in this file.

The format is based on [Keep a Changelog](https://keepachangelog.com/en/1.0.0/),
and this project adheres to [Semantic Versioning](https://semver.org/spec/v2.0.0.html).

---

## [1.0.0] - 2026-08-06

### ✨ Added
- **LangGraph Multi-Agent Planner**: Complete 7-node pipeline orchestrating Candidate fetch, Job analysis, ATS matching, Resume optimization, AI Critic evaluation, and DOCX/PDF generation.
- **FastAPI REST API Layer**: 25+ production endpoints supporting candidates, job listings, ATS analysis, optimization, application tracking, and system metrics.
- **React 19 + Vite Frontend**: Modern SaaS UI supporting dark/light mode toggle, TanStack Query integration, Framer Motion animations, and Recharts analytics dashboard.
- **Multi-Format Resume Processing**: PDF parsing via `pdfplumber` and formatted DOCX/PDF document compilation via `python-docx`.
- **Docker Containerization**: Multi-stage Dockerfiles for backend and frontend with production Nginx reverse proxy and Docker Compose health checks.
- **Comprehensive Documentation Suite**: `README.md`, `ARCHITECTURE.md`, `API_DOCUMENTATION.md`, `DATABASE.md`, `DEVELOPER_GUIDE.md`, and 12 Mermaid architecture diagrams in `DIAGRAMS.md`.

### 🛡️ Security & Performance Fixes
- Added 30-second connection timeout to SQLite database initialization to eliminate database lock contention in multi-worker environments.
- Implemented strict PDF upload file size (10 MB cap) and header magic-byte validation (`%PDF-`).
- Added client timeout (`30s`) and structured error handling for Groq SDK rate-limiting and connection failures.
- Added database session rollback handling to LangGraph node exception paths.
- Normalized CORS origins parsing to handle trailing slashes and strict environment overrides.

---

## [0.1.0-alpha] - 2026-03-21
- Initial proof of concept for standalone PDF parsing and job scraping.
