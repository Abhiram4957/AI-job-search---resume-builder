# Backend Dockerfile for AgentHire FastAPI Service
FROM python:3.11-slim

# Set environment variables
ENV PYTHONUNBUFFERED=1 \
    PYTHONDONTWRITEBYTECODE=1 \
    DEBIAN_FRONTEND=noninteractive

WORKDIR /app

# Install system utilities (curl for health check, build tools for packages)
RUN apt-get update && apt-get install -y --no-install-recommends \
    curl \
    build-essential \
 && rm -rf /var/lib/apt/lists/*

# Copy and install python dependencies
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# Copy application source code and scripts
COPY . .

# Ensure startup script permissions
RUN chmod +x ./scripts/start-backend.sh

# Expose backend port
EXPOSE 8000

# Container healthcheck using backend /health endpoint
HEALTHCHECK --interval=10s --timeout=5s --start-period=5s --retries=3 \
  CMD curl -f http://localhost:8000/health || exit 1

# Launch production server via startup script
CMD ["sh", "./scripts/start-backend.sh"]
