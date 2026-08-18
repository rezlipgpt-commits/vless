#!/usr/bin/env bash
# AutoVless v3 | measure how fast the clean-IP engine really is
set -euo pipefail
APP_DIR=${APP_DIR:-/opt/autovless}
cd "$APP_DIR"
if [ -f .env ]; then set -a; . ./.env; set +a; fi
PY=./venv/bin/python
if [ ! -x "$PY" ]; then PY=python3; fi
time $PY main.py --scan
