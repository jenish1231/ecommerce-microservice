# Build context must be the parent `backend/` directory.
#
#   docker build -f inventory-service/Dockerfile -t inventory-service ../

FROM python:3.13-slim AS base

ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1

COPY --from=ghcr.io/astral-sh/uv:latest /uv /usr/local/bin/uv

WORKDIR /app

COPY proto/ /app/proto/
COPY inventory-service/ /app/inventory-service/

WORKDIR /app/inventory-service

RUN uv sync --frozen --no-dev

FROM base AS dev

CMD ["uv", "run", "watchmedo", "auto-restart", \
     "--directory=.", \
     "--pattern=*.py", \
     "--recursive", \
     "--", \
     "python", "main.py"]

FROM base AS prod

CMD ["uv", "run", "python", "main.py"]
