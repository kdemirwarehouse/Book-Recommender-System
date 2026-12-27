# Build from the repository root: docker build -f backend/Dockerfile .
FROM ghcr.io/astral-sh/uv:0.14.0 AS uv

FROM python:3.12-slim AS base
ENV UV_COMPILE_BYTECODE=1 UV_LINK_MODE=copy UV_PYTHON_DOWNLOADS=never
WORKDIR /app
COPY --from=uv /uv /bin/uv
COPY backend/pyproject.toml backend/uv.lock backend/README.md ./
COPY backend/src ./src

FROM base AS train
RUN uv sync --locked --no-dev --group train
COPY data/raw /data/raw
RUN .venv/bin/shelfmate-train --data /data/raw --output /app/artifacts

FROM base AS build
RUN uv sync --locked --no-default-groups --no-editable

FROM python:3.12-slim
WORKDIR /app
ENV PATH="/app/.venv/bin:$PATH" SHELFMATE_ARTIFACT_DIR=/app/artifacts PORT=8000
COPY --from=build /app/.venv ./.venv
COPY --from=train /app/artifacts ./artifacts
RUN useradd --system --no-create-home app
USER app
EXPOSE 8000
HEALTHCHECK --interval=10s --timeout=3s --start-period=10s \
  CMD ["python", "-c", "import os, urllib.request as r; r.urlopen(f'http://127.0.0.1:{os.environ[\"PORT\"]}/health')"]
# Hosting platforms choose the port through PORT.
CMD ["sh", "-c", "exec uvicorn --factory shelfmate.api.app:create_app --host 0.0.0.0 --port $PORT"]
