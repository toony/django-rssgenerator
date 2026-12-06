#!/bin/sh
# Container entrypoint: prepares the app, then execs the given command
# (gunicorn for the web service, `manage.py process_tasks` for the worker).
set -e

cd /app

echo "Applying database migrations..."
python manage.py migrate --noinput

echo "Collecting static files..."
python manage.py collectstatic --noinput

exec "$@"
