#!/bin/sh
# Prepare the database, then start the command (gunicorn by default).
set -e

DATA_DIR="${TURKEYRUN_DATA_DIR:-/data}"
if [ ! -w "$DATA_DIR" ]; then
    echo "ERROR: $DATA_DIR is not writable by user $(id -u). Check the volume." >&2
    exit 1
fi

python manage.py migrate --noinput
exec "$@"
