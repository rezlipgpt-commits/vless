#!/usr/bin/env bash
# AutoVless v3 | database + env backup
set -euo pipefail
APP_DIR=${APP_DIR:-/opt/autovless}
OUT=${1:-/root/autovless-backups}
mkdir -p "$OUT"
STAMP=$(date +%F-%H%M)
tar czf "$OUT/autovless-$STAMP.tar.gz" -C "$APP_DIR" autovless.db .env 2>/dev/null || true
ls -lh "$OUT" | tail -5
echo "backup -> $OUT/autovless-$STAMP.tar.gz"
