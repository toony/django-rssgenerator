#!/bin/sh
# Local development environment (no Docker):
#   - creates a virtualenv next to the repository (../rssgenerator-env)
#   - installs the app in editable mode + dev requirements
#   - runs the embedded project with the Django dev server
#
# Usage: ./scripts/dev.sh [extra manage.py args, e.g. "0.0.0.0:8000"]
set -e

ROOT=$(cd "$(dirname "$0")/.." && pwd)
VENV=${VENV:-"$ROOT/../rssgenerator-env"}
# Django 2.2 needs Python 3.8/3.9; override if python3 is newer, e.g.:
#   PYTHONBIN=python3.10 ./scripts/dev.sh
PYTHONBIN=${PYTHONBIN:-python3}

if [ ! -d "$VENV" ]; then
    if ! "$PYTHONBIN" -m venv "$VENV" 2>/dev/null; then
        # Debian/Ubuntu without the python3-venv package (no ensurepip):
        # create the venv without pip, then bootstrap pip
        "$PYTHONBIN" -m venv --without-pip "$VENV"
        curl -sSL https://bootstrap.pypa.io/get-pip.py -o "$VENV/get-pip.py"
        "$VENV/bin/python" "$VENV/get-pip.py" --quiet
        rm -f "$VENV/get-pip.py"
    fi
fi
. "$VENV/bin/activate"

pip install --upgrade pip
pip install -r "$ROOT/requirements-dev.txt"
pip install -e "$ROOT"

cd "$ROOT/deploy/project"

export SECRET_KEY=${SECRET_KEY:-dev-only-insecure-secret-key}
export DEBUG=${DEBUG:-true}
export ALLOWED_HOSTS=${ALLOWED_HOSTS:-*}
export RSSGENERATOR_DATA_DIR=${RSSGENERATOR_DATA_DIR:-"$ROOT/../localData"}
export STATIC_ROOT=${STATIC_ROOT:-"$ROOT/../rssgenerator-static"}

python manage.py migrate

echo "Admin UI: http://127.0.0.1:8000/admin (create a user with: python manage.py createsuperuser)"
echo "Run background tasks in another shell: python manage.py process_tasks"
exec python manage.py runserver "$@"
