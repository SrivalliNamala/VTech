#!/bin/bash
set -e

BACKUP_DIR="${BACKUP_DIR:-/backups}"
RETENTION_DAYS="${RETENTION_DAYS:-30}"
TIMESTAMP=$(date +%Y%m%d_%H%M%S)
DB_NAME="${DB_NAME:-vtech}"
DB_USER="${DB_USER:-postgres}"
BACKUP_FILE="${BACKUP_DIR}/${DB_NAME}_${TIMESTAMP}.sql.gz"
LATEST_LINK="${BACKUP_DIR}/latest.sql.gz"

mkdir -p "$BACKUP_DIR"

echo "[$(date)] Starting backup of $DB_NAME..."

pg_dump -h "$DB_HOST" -U "$DB_USER" -d "$DB_NAME" \
    --no-owner --no-acl \
    --format=custom \
    --compress=9 \
    --file="${BACKUP_DIR}/${DB_NAME}_${TIMESTAMP}.dump"
echo "[$(date)] Database dump created."

pg_dump -h "$DB_HOST" -U "$DB_USER" -d "$DB_NAME" \
    --no-owner --no-acl \
    --clean --if-exists \
    | gzip > "$BACKUP_FILE"
echo "[$(date)] SQL dump compressed: $BACKUP_FILE"

cp "$BACKUP_FILE" "$LATEST_LINK"
echo "[$(date)] Latest backup symlink updated."

if [ -n "$S3_BACKUP_BUCKET" ]; then
    aws s3 cp "$BACKUP_FILE" "s3://${S3_BACKUP_BUCKET}/database/${DB_NAME}_${TIMESTAMP}.sql.gz" --storage-class STANDARD_IA
    aws s3 cp "$BACKUP_FILE" "s3://${S3_BACKUP_BUCKET}/database/latest.sql.gz"
    echo "[$(date)] Backup uploaded to S3: s3://${S3_BACKUP_BUCKET}/database/"
fi

find "$BACKUP_DIR" -name "${DB_NAME}_*.dump" -mtime +$RETENTION_DAYS -delete
find "$BACKUP_DIR" -name "${DB_NAME}_*.sql.gz" -mtime +$RETENTION_DAYS -delete
echo "[$(date)] Old backups cleaned (retention: ${RETENTION_DAYS}d)."

if [ -d "$MEDIA_ROOT" ] && [ -n "$S3_BACKUP_BUCKET" ]; then
    aws s3 sync "$MEDIA_ROOT" "s3://${S3_BACKUP_BUCKET}/media/" --storage-class STANDARD_IA
    echo "[$(date)] Media files synced to S3."
fi

echo "[$(date)] Backup complete."