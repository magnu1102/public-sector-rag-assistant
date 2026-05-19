# syntax=docker/dockerfile:1.7

FROM python:3.12-slim

# Install uv from the official image.
COPY --from=ghcr.io/astral-sh/uv:0.4 /uv /uvx /usr/local/bin/

ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1 \
    UV_LINK_MODE=copy \
    UV_SYSTEM_PYTHON=1

WORKDIR /app

# Install dependencies into the system interpreter so the dev bind-mount of
# /app at runtime can't shadow a project-local .venv. We pin only minimum
# versions here — a proper lock file is a future improvement (uv.lock + uv sync).
RUN uv pip install --system --no-cache \
        "fastapi>=0.115" \
        "uvicorn[standard]>=0.30" \
        "sqlalchemy[asyncio]>=2.0.30" \
        "asyncpg>=0.29" \
        "alembic>=1.13" \
        "pgvector>=0.3" \
        "pydantic>=2.7" \
        "pydantic-settings>=2.3" \
        "anthropic>=0.40" \
        "openai>=1.40" \
        "httpx>=0.27" \
        "python-frontmatter>=1.1" \
        "pypdf>=4.3" \
        "tiktoken>=0.7"

# Bake the source into the image. `docker-compose.yml` bind-mounts ./backend
# over /app in dev so edits hot-reload; in non-dev runs the baked copy is used.
COPY . .

EXPOSE 8000

CMD ["sh", "-c", "alembic upgrade head && uvicorn app.main:app --host 0.0.0.0 --port 8000 --reload"]
