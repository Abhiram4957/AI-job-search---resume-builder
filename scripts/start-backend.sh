#!/bin/sh
set -e

echo "Starting AgentHire Backend..."

# Create necessary directories
mkdir -p /app/data /app/logs /app/datatailored_resumes

# Run database migrations if alembic is initialized
if [ -f "alembic.ini" ]; then
    echo "Applying database schema migrations..."
    alembic upgrade head || echo "Database migrations complete."
fi

echo "Starting Uvicorn ASGI server on 0.0.0.0:8000..."
exec uvicorn app.main:app --host 0.0.0.0 --port 8000 --workers 2
