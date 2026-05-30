# Build context must be the `backend/workers/` directory.
#
#   docker build -t workers .

FROM python:3.13-slim AS base

ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1

COPY --from=ghcr.io/astral-sh/uv:latest /uv /usr/local/bin/uv

WORKDIR /app

COPY pyproject.toml uv.lock ./

RUN uv sync --frozen --no-dev

COPY . .

FROM base AS dev

CMD ["uv", "run", "python", "main.py"]

FROM base AS prod

CMD ["uv", "run", "python", "main.py"]
