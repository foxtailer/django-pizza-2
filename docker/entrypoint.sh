#!/bin/sh
set -eu

SQLITE_PATH="${SQLITE_PATH:-/app/data/db.sqlite3}"
SQLITE_DIR="$(dirname "$SQLITE_PATH")"

mkdir -p "$SQLITE_DIR"
chown app:app "$SQLITE_DIR"
gosu app:app python manage.py migrate --noinput
gosu app:app python manage.py shell -c "
from django.core.management import call_command
from main.models import Categories, Ingredient, Product

for model, fixture in (
    (Categories, 'fixtures/categories.json'),
    (Ingredient, 'fixtures/ingredients.json'),
    (Product, 'fixtures/products.json'),
):
    if not model.objects.exists():
        call_command('loaddata', fixture)
"

exec gosu app:app gunicorn \
    --bind "0.0.0.0:${PORT:-8000}" \
    --no-control-socket \
    --workers "${WEB_CONCURRENCY:-2}" \
    --access-logfile - \
    --error-logfile - \
    app.wsgi:application
