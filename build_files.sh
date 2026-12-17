#!/usr/bin/env bash
set -o errexit

python3 -m venv /tmp/build_venv
/tmp/build_venv/bin/pip install --no-cache-dir -r requirements.txt
/tmp/build_venv/bin/python manage.py collectstatic --noinput --clear
