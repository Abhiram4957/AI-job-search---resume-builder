# Contributing to AgentHire 🚀

Thank you for your interest in contributing to **AgentHire**! We welcome contributions from developers, researchers, and technical writers of all experience levels.

---

## 📜 Code of Conduct

By participating in this project, you agree to abide by our **[Code of Conduct](CODE_OF_CONDUCT.md)**. Please report unacceptable behavior to `maintainers@agenthire.ai`.

---

## 🛠️ How to Contribute

### 1. Reporting Bugs
- Search existing [GitHub Issues](https://github.com/Abhiram4957/AI-job-search---resume-builder/issues) to ensure your bug hasn't already been reported.
- If not, create a new issue using our **[Bug Report Template](.github/ISSUE_TEMPLATE/bug_report.md)**.
- Include OS version, Python/Node versions, steps to reproduce, and error logs.

### 2. Suggesting Features
- Open an issue using our **[Feature Request Template](.github/ISSUE_TEMPLATE/feature_request.md)**.
- Describe the problem your feature solves and present your proposed solution.

### 3. Submitting Pull Requests (PRs)

1. **Fork the Repository**:
   Click the **Fork** button on top right of the GitHub repository.

2. **Clone your Fork**:
   ```bash
   git clone https://github.com/YOUR_USERNAME/AI-job-search---resume-builder.git
   cd AI-job-search---resume-builder
   ```

3. **Create a Feature Branch**:
   ```bash
   git checkout -b feature/my-new-feature
   ```

4. **Set Up Local Environment**:
   - Backend: Create venv, install `requirements.txt`.
   - Frontend: `cd frontend && npm install`.

5. **Make Changes & Test**:
   - Verify Python code imports cleanly (`python -c "import app.main"`).
   - Verify frontend builds cleanly (`npm run build`).

6. **Commit & Push**:
   ```bash
   git commit -m "feat(planner): add retry strategy for LLM calls"
   git push origin feature/my-new-feature
   ```

7. **Open Pull Request**:
   Fill out our **[PR Template](.github/PULL_REQUEST_TEMPLATE.md)** completely.

---

## 🎨 Style Guidelines

- **Python**: Follow PEP 8 standards. Use type annotations (`from __future__ import annotations`).
- **TypeScript**: Strict mode enabled. Prefer functional React components.
- **Commit Messages**: Follow Conventional Commits format (`feat:`, `fix:`, `docs:`, `chore:`).

---

## ❓ Questions?
Feel free to ask in GitHub Discussions or join our community chat!
