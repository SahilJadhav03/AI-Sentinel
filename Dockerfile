# ==================================
# AI Sentinel - Production Dockerfile
# ==================================

FROM python:3.11-slim

# Labels
LABEL maintainer="AI Sentinel Team"
LABEL version="2.0"
LABEL description="AI Sentinel - Enterprise AI Security Gateway"

# Environment
ENV PYTHONDONTWRITEBYTECODE=1
ENV PYTHONUNBUFFERED=1
ENV PYTHONPATH=/app

# Working directory
WORKDIR /app

# Install system dependencies
RUN apt-get update && apt-get install -y \
    curl \
    && rm -rf /var/lib/apt/lists/*

# Install Python dependencies
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# Copy application
COPY app/ app/
COPY sentinel.py .
COPY frontend/ frontend/

# Create non-root user
RUN useradd -m sentinel && chown -R sentinel:sentinel /app
USER sentinel

# Expose port
EXPOSE 8000

# Health check
HEALTHCHECK --interval=30s --timeout=10s --start-period=5s --retries=3 \
    CMD curl -f http://localhost:8000/health || exit 1

# Default command
CMD ["uvicorn", "app.main:app", "--host", "0.0.0.0", "--port", "8000"]

# Alternative: Use CLI
# CMD ["python", "sentinel.py", "run"]
