# ---- Builder stage: resolve and install dependencies only ----
FROM python:3.11-slim AS builder

WORKDIR /build

COPY requirements.txt .
RUN pip install --no-cache-dir --prefix=/install -r requirements.txt

# ---- Runtime stage: slim image with just the app + installed deps ----
FROM python:3.11-slim

# Non-root user to run the app as
RUN useradd --create-home --shell /bin/bash app

WORKDIR /app

# Bring in only the installed dependencies from the builder stage
COPY --from=builder /install /usr/local

# Bring in only the backend package needed to run the API.
# Tests, docs, frontend dev files, and secrets are intentionally not copied.
COPY app/ ./app/

RUN chown -R app:app /app

USER app

EXPOSE 8000

HEALTHCHECK --interval=30s --timeout=3s --start-period=5s --retries=3 \
    CMD python -c "import urllib.request; urllib.request.urlopen('http://localhost:8000/health')" || exit 1

CMD ["uvicorn", "app.main:app", "--host", "0.0.0.0", "--port", "8000"]
