# Build context must be the parent `backend/` directory.
#
#   docker build -f gateway/Dockerfile -t gateway ../

FROM python:3.13-slim AS base

ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1

COPY --from=ghcr.io/astral-sh/uv:latest /uv /usr/local/bin/uv

WORKDIR /app

COPY proto/ /app/proto/
COPY gateway/ /app/gateway/

WORKDIR /app/gateway

RUN uv sync --frozen --no-dev

FROM base AS dev

CMD ["uv", "run", "uvicorn", "main:app", "--host", "0.0.0.0", "--port", "8000", "--reload"]

FROM base AS prod

CMD ["uv", "run", "uvicorn", "main:app", "--host", "0.0.0.0", "--port", "8000"]
