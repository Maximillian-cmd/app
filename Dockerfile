FROM python:3.12-alpine@sha256:7747d47f92cfca63a6e2b50275e23dba8407c30d8ae929a88ddd49a5d3f2d331 AS builder

ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1

WORKDIR /app

RUN apk upgrade --no-cache && apk add --no-cache build-base=0.5-r3

COPY pyproject.toml poetry.lock ./

RUN pip install --no-cache-dir poetry==2.3.2 \
    && poetry config virtualenvs.create false \
    && poetry install --no-interaction --no-root --no-cache

FROM python:3.12-alpine@sha256:7747d47f92cfca63a6e2b50275e23dba8407c30d8ae929a88ddd49a5d3f2d331

ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1

WORKDIR /app

RUN apk upgrade --no-cache && \
    addgroup -g 1000 app && \
    adduser -D -H -u 1000 -G app appuser

COPY --from=builder /usr/local /usr/local
COPY --chown=1000:1000 api ./api
COPY --chown=1000:1000 application ./application
COPY --chown=1000:1000 domain ./domain
COPY --chown=1000:1000 infrastructure ./infrastructure
COPY --chown=1000:1000 config.py main.py ./

USER 1000:1000

EXPOSE 8000

HEALTHCHECK --interval=30s --timeout=5s --start-period=5s --retries=3 \
  CMD wget --no-verbose --tries=1 --spider http://localhost:8000/health || exit 1

LABEL version="1.2.0" \
      description="Улучшенный докер образ с best practices для безопасности" \
      maintainer="Golikov 'Maximillian' Anton"

CMD ["uvicorn", "main:app", "--host", "0.0.0.0", "--port", "8000"]
