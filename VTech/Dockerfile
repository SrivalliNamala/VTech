FROM python:3.12-slim-bookworm AS builder

ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1 \
    PIP_NO_CACHE_DIR=1

RUN apt-get update && apt-get install -y --no-install-recommends \
    gcc libpq-dev && \
    rm -rf /var/lib/apt/lists/*

WORKDIR /app

COPY requirements/ requirements/
RUN pip install --user --no-compile --no-cache-dir -r requirements/prod.txt


FROM python:3.12-slim-bookworm AS runtime

ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1 \
    PATH=/root/.local/bin:$PATH \
    DJANGO_ENV=production \
    DJANGO_SETTINGS_MODULE=VTech.settings

RUN apt-get update && apt-get install -y --no-install-recommends \
    libpq5 curl && \
    rm -rf /var/lib/apt/lists/*

RUN addgroup --system --gid 1000 django && \
    adduser --system --uid 1000 --gid 1000 django

COPY --from=builder /root/.local /root/.local

WORKDIR /app

COPY --chown=django:django . .

RUN mkdir -p /app/static /app/media /app/logs && \
    chown -R django:django /app/static /app/media /app/logs

USER django

RUN python manage.py collectstatic --noinput --settings=VTech.settings.prod 2>/dev/null || true

EXPOSE 8000

ENTRYPOINT ["deploy/scripts/entrypoint.sh"]
CMD ["gunicorn", "VTech.wsgi:application", "--config", "deploy/gunicorn/gunicorn.conf.py"]