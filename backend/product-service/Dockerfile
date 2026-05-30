# Build context must be the parent `backend/` directory so the shared
# `proto` package is reachable.
#
#   docker build -f product-service/Dockerfile -t product-service ../
#
# Or via docker-compose:
#   context: ../
#   dockerfile: product-service/Dockerfile

# ── base ──────────────────────────────────────────────────────────────────────
FROM python:3.13-slim AS base

ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1

# Install uv
COPY --from=ghcr.io/astral-sh/uv:latest /uv /usr/local/bin/uv

WORKDIR /app

# Copy the shared proto package first (needed as editable dep)
COPY proto/ /app/proto/

# Copy service source
COPY product-service/ /app/product-service/

WORKDIR /app/product-service

# Install production dependencies (no dev extras)
RUN uv sync --frozen --no-dev

# ── dev ───────────────────────────────────────────────────────────────────────
FROM base AS dev

# Install watchdog for hot-reload
RUN uv add watchdog

CMD ["uv", "run", "watchmedo", "auto-restart", \
     "--directory=.", \
     "--pattern=*.py", \
     "--recursive", \
     "--", \
     "python", "main.py"]

# ── prod ──────────────────────────────────────────────────────────────────────
FROM base AS prod

CMD ["uv", "run", "python", "main.py"]
