#!/bin/bash
set -e

if [ -z "$1" ]; then
    echo "Usage: $0 <backup-file>"
    echo "       $0 latest          # Restore from latest backup"
    exit 1
fi

BACKUP_DIR="${BACKUP_DIR:-/backups}"
DB_NAME="${DB_NAME:-vtech}"
DB_USER="${DB_USER:-postgres}"

if [ "$1" = "latest" ]; then
    RESTORE_FILE="$BACKUP_DIR/latest.sql.gz"
else
    RESTORE_FILE="$1"
fi

if [ ! -f "$RESTORE_FILE" ]; then
    echo "Error: Backup file not found: $RESTORE_FILE"
    exit 1
fi

echo "[$(date)] Restoring database $DB_NAME from $RESTORE_FILE..."

gunzip -c "$RESTORE_FILE" | psql -h "$DB_HOST" -U "$DB_USER" -d "$DB_NAME" --set ON_ERROR_STOP=1

echo "[$(date)] Running post-restore management commands..."
python manage.py migrate --noinput
python manage.py clearsessions
python manage.py collectstatic --noinput --clear

echo "[$(date)] Restore complete."