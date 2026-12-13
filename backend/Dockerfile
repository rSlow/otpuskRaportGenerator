FROM python:3.12-slim

# uv — тот же инструмент, что и локально
COPY --from=ghcr.io/astral-sh/uv:latest /uv /uvx /bin/

WORKDIR /app

ENV UV_COMPILE_BYTECODE=1 \
    UV_LINK_MODE=copy \
    PYTHONUNBUFFERED=1 \
    PYTHONDONTWRITEBYTECODE=1

# Сначала зависимости отдельным слоем — быстрее пересборка
COPY pyproject.toml uv.lock ./
RUN uv sync --frozen --no-dev

COPY app ./app
COPY templates ./templates
COPY scripts ./scripts

ENV PATH="/app/.venv/bin:$PATH" \
    DATABASE_PATH=/data/app.db \
    TEMPLATES_DIR=/app/templates

EXPOSE 8000

CMD ["uvicorn", "app.main:app", "--host", "0.0.0.0", "--port", "8000"]
