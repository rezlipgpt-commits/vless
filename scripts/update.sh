#!/usr/bin/env bash
# AutoVless v3 | pull latest code and restart safely
set -euo pipefail
APP_DIR=${APP_DIR:-/opt/autovless}
cd "$APP_DIR"
echo '==> backing up database'
cp -f autovless.db "autovless.db.bak.$(date +%F-%H%M)" 2>/dev/null || true
echo '==> pulling latest code'
git pull --rebase --autostash
echo '==> updating dependencies'
./venv/bin/pip install -r requirements.txt >/dev/null
chown -R autovless:autovless "$APP_DIR"
echo '==> restarting service'
systemctl restart autovless
sleep 2
systemctl status autovless --no-pager -l | head -20
