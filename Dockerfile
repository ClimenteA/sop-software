# syntax=docker/dockerfile:1

# ---------------------------------------------------------------------------
# Builder: install the locked dependencies into a self-contained .venv
# ---------------------------------------------------------------------------
FROM ghcr.io/astral-sh/uv:python3.12-bookworm-slim AS builder

ENV UV_COMPILE_BYTECODE=1 \
    UV_LINK_MODE=copy \
    UV_PYTHON_DOWNLOADS=never

WORKDIR /app

# Dependencies are cached separately from the application source.
COPY pyproject.toml uv.lock ./
RUN --mount=type=cache,target=/root/.cache/uv \
    uv sync --frozen --no-dev --no-install-project

COPY . .
RUN --mount=type=cache,target=/root/.cache/uv \
    uv sync --frozen --no-dev


# ---------------------------------------------------------------------------
# Runtime: only Python + the prepared virtualenv and application files
# ---------------------------------------------------------------------------
FROM python:3.12-slim-bookworm AS runtime

ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1 \
    PATH="/app/.venv/bin:$PATH" \
    DATA_PATH=/home/storage \
    STORAGE_PATH=/home/storage

RUN groupadd --system app \
    && useradd --system --gid app --home-dir /app app \
    && mkdir -p /home/storage \
    && chown -R app:app /home/storage

WORKDIR /app
COPY --from=builder --chown=app:app /app /app

USER app
EXPOSE 3000

CMD ["python", "main.py"]
