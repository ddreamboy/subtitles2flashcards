FROM python:3.12-slim

COPY --from=ghcr.io/astral-sh/uv:0.10.4 /uv /usr/local/bin/uv

WORKDIR /app

COPY pyproject.toml uv.lock ./
RUN UV_PROJECT_ENVIRONMENT=/opt/venv uv sync --frozen --no-dev

ENV PATH="/opt/venv/bin:$PATH" \
    NLTK_DATA=/opt/venv/nltk_data

RUN python -c "import nltk; nltk.download('stopwords', download_dir='/opt/venv/nltk_data', quiet=True)"

COPY . .

RUN groupadd -r appuser && useradd -r -g appuser appuser && \
    chown -R appuser:appuser /app

USER appuser

CMD ["uvicorn", "main:app", "--host", "0.0.0.0", "--port", "8000"]
