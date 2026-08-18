#!/usr/bin/env bash
# AutoVless v3 | quick start (loads .env then runs the bot)
set -e
cd "$(dirname "$0")"
if [ -f .env ]; then
  set -a
  # shellcheck disable=SC1091
  . ./.env
  set +a
fi
if [ -d venv ]; then
  # shellcheck disable=SC1091
  . venv/bin/activate
fi
exec python3 main.py "$@"
