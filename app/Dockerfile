# syntax=docker/dockerfile:1

FROM python:3.11-slim AS base

ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1 \
    PIP_DISABLE_PIP_VERSION_CHECK=1

# System deps for psycopg2, etc.
RUN apt-get update && apt-get install -y --no-install-recommends \
    build-essential gcc curl git \
 && rm -rf /var/lib/apt/lists/*

WORKDIR /app

# Install CPU-only requirements (file is at repo root)
COPY requirements.server.txt /tmp/requirements.txt
RUN pip install --no-cache-dir --upgrade pip wheel setuptools \
 && pip install --no-cache-dir -r /tmp/requirements.txt

# App source
COPY app/ /app/

# Drop privileges
RUN useradd -m appuser && chown -R appuser:appuser /app
USER appuser

ENV PORT=8080
EXPOSE 8080

CMD ["python", "-m", "uvicorn", "app.main:app", "--host", "0.0.0.0", "--port", "8080"]
