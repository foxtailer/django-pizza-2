#!/bin/sh
set -eu

MEDIA_ROOT="${MEDIA_ROOT:-/app/data/media}"

mkdir -p "$MEDIA_ROOT"
chown app:app "$MEDIA_ROOT"
if [ -z "${DATABASE_URL:-}" ]; then
    SQLITE_PATH="${SQLITE_PATH:-/app/data/db.sqlite3}"
    SQLITE_DIR="$(dirname "$SQLITE_PATH")"
    mkdir -p "$SQLITE_DIR"
    chown app:app "$SQLITE_DIR"
fi
gosu app:app cp -rn /app/media-seed/. "$MEDIA_ROOT"/
gosu app:app python manage.py migrate --noinput

exec gosu app:app gunicorn \
    --bind "0.0.0.0:${PORT:-8000}" \
    --workers "${WEB_CONCURRENCY:-2}" \
    --access-logfile - \
    --error-logfile - \
    app.wsgi:application
