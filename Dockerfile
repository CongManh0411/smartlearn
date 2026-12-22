# Stage 1: Build React + Vite Frontend SPA
FROM node:22-alpine AS frontend-builder
WORKDIR /build/frontend
COPY frontend/package.json frontend/package-lock.json ./
RUN npm ci
COPY frontend/ ./
RUN npm run build

# Stage 2: Python Production Runtime (Gunicorn + Uvicorn workers, tối ưu dung lượng & RAM)
FROM python:3.12-slim AS runtime

ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1 \
    PIP_NO_CACHE_DIR=1 \
    DEBUG=false \
    SHOW_DEMO_ACCOUNTS=false \
    PORT=8000 \
    WEB_CONCURRENCY=2

WORKDIR /srv/smartlearn

RUN addgroup --system appgroup && adduser --system --ingroup appgroup appuser

COPY requirements.prod.txt ./
RUN pip install --upgrade pip && pip install -r requirements.prod.txt

COPY app ./app
COPY database ./database
COPY scripts ./scripts
COPY alembic.ini ./
COPY alembic ./alembic
COPY --from=frontend-builder /build/frontend/dist ./frontend/dist

RUN chown -R appuser:appgroup /srv/smartlearn
USER appuser

EXPOSE 8000

HEALTHCHECK --interval=30s --timeout=5s --start-period=25s --retries=3 \
    CMD python -c "import os, urllib.request; urllib.request.urlopen(f'http://127.0.0.1:{os.getenv(\"PORT\", \"8000\")}/health', timeout=3)" || exit 1

CMD ["sh", "-c", "gunicorn app.main:app -k uvicorn.workers.UvicornWorker --bind 0.0.0.0:${PORT:-8000} --workers ${WEB_CONCURRENCY:-2} --timeout 120 --access-logfile -"]
