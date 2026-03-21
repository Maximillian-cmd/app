FROM python:3.12-alpine AS builder

ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1

WORKDIR /app

# hadolint ignore=DL3018
RUN apk add --no-cache build-base

COPY pyproject.toml poetry.lock ./

# hadolint ignore=DL3013,DL3042
RUN pip install --no-cache-dir poetry \
    && pip install --upgrade pip \
    && poetry config virtualenvs.create false \
    && poetry install --no-interaction --no-root


FROM python:3.12-alpine

ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1

WORKDIR /app

# hadolint ignore=DL3018
RUN apk update && apk upgrade \
    && adduser -D appuser

COPY --from=builder /usr/local/lib/python3.12 /usr/local/lib/python3.12
COPY --from=builder /usr/local/bin /usr/local/bin

COPY . .

RUN chown -R appuser:appuser /app

USER appuser

EXPOSE 8000

CMD ["uvicorn", "main:app", "--host", "0.0.0.0", "--port", "8000"]