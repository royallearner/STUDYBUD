#!/usr/bin/env sh
set -eu

# Seed default media files (e.g. avatar.svg) into the persisted volume if missing
if [ -d /app/static/images ] && [ -d /app/media ]; then
  cp -rn /app/static/images/* /app/media/ 2>/dev/null || true
fi

python manage.py collectstatic --noinput
python manage.py migrate --noinput

exec "$@"
