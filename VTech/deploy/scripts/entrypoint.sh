#!/bin/bash
set -e

echo "Running entrypoint script..."

DJANGO_ENV=${DJANGO_ENV:-production}

until pg_isready -h "$DB_HOST" -p "${DB_PORT:-5432}" -U "$DB_USER" 2>/dev/null; do
    echo "Waiting for PostgreSQL at $DB_HOST:$DB_PORT..."
    sleep 2
done
echo "PostgreSQL is ready."

until redis-cli -u "${REDIS_URL:-redis://redis:6379/1}" ping 2>/dev/null; do
    echo "Waiting for Redis..."
    sleep 2
done
echo "Redis is ready."

if [ "$DJANGO_ENV" = "production" ]; then
    export DJANGO_SETTINGS_MODULE=VTech.settings.prod
fi

echo "Running migrations..."
python manage.py migrate --noinput

echo "Collecting static files..."
python manage.py collectstatic --noinput --clear

echo "Creating cache table..."
python manage.py createcachetable --dry-run 2>/dev/null || python manage.py createcachetable

if [ "$DJANGO_SUPERUSER_EMAIL" ] && [ "$DJANGO_SUPERUSER_PASSWORD" ]; then
    echo "Creating superuser..."
    python manage.py createsuperuser \
        --email "$DJANGO_SUPERUSER_EMAIL" \
        --noinput 2>/dev/null || true
fi

echo "Entrypoint complete. Starting server..."

exec "$@"