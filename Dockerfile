
FROM python:3.11-slim AS test
ENV PYTHONDONTWRITEBYTECODE=1 PYTHONUNBUFFERED=1
WORKDIR /app
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt
COPY pytest.ini .
COPY src ./src
COPY tests ./tests
CMD ["pytest", "-v"]

# ---- runtime stage: the small image we ship, no test tools, non-root user ----
FROM python:3.11-slim AS runtime
ENV PYTHONDONTWRITEBYTECODE=1 PYTHONUNBUFFERED=1
RUN useradd --create-home --uid 1000 appuser
WORKDIR /app
COPY src ./src
USER appuser
CMD ["python", "-m", "src.main"]