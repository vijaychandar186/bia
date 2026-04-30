FROM python:3.13-slim AS base

COPY --from=ghcr.io/astral-sh/uv:latest /uv /usr/local/bin/uv

WORKDIR /app

# ── dependency layer ──────────────────────────────────────────────────────────
COPY pyproject.toml uv.lock ./
RUN uv sync --frozen --no-dev --no-install-project

# ── source ────────────────────────────────────────────────────────────────────
COPY app/ ./app/
COPY api.py main.py ./
COPY data/ ./data/

RUN uv sync --frozen --no-dev

EXPOSE 8000

# Use the venv directly — avoids uv re-syncing dev deps on every container start
CMD ["/app/.venv/bin/uvicorn", "api:app", "--host", "0.0.0.0", "--port", "8000"]
