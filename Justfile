set dotenv-load := false

# ── Python ────────────────────────────────────────────────────────────────────

test *args:
    uv run pytest {{args}}

lint:
    uv run ruff check .
    uv run mypy main.py app/ tests/

fmt:
    uv run ruff format .
    uv run ruff check --fix .

validate: lint test

analyse:
    uv run python main.py analyse

plot:
    uv run python main.py plot

notebook:
    uv run jupyter notebook notebooks/

# ── Docker ────────────────────────────────────────────────────────────────────

up:
    docker compose up --build -d

down:
    docker compose down

logs *args:
    docker compose logs -f {{args}}

ps:
    docker compose ps

# ── Frontend (local dev) ──────────────────────────────────────────────────────

dev-api:
    uv run uvicorn api:app --reload --port 8000

dev-web:
    cd frontend && bun dev
