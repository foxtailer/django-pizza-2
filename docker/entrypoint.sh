#!/bin/sh
set -eu

SQLITE_PATH="${SQLITE_PATH:-/app/data/db.sqlite3}"
SQLITE_DIR="$(dirname "$SQLITE_PATH")"

mkdir -p "$SQLITE_DIR"
chown app:app "$SQLITE_DIR"
gosu app:app python manage.py migrate --noinput
gosu app:app python manage.py shell -c "
from django.core.management import call_command
from main.models import Categories
if not Categories.objects.exists():
    call_command(
        'loaddata',
        'fixtures/categories.json',
        'fixtures/ingredients.json',
        'fixtures/products.json',
    )
"

exec gosu app:app gunicorn \
    --bind "0.0.0.0:${PORT:-8000}" \
    --no-control-socket \
    --workers "${WEB_CONCURRENCY:-2}" \
    --access-logfile - \
    --error-logfile - \
    app.wsgi:application
