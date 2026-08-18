#!/usr/bin/env bash
# AutoVless v3 | push this folder to GitHub in one shot
# usage:  bash scripts/github-push.sh [repo-url]
set -euo pipefail
REPO=${1:-https://github.com/arjeyproject/AutoVless.git}
cd "$(dirname "${BASH_SOURCE[0]}")"/..
git init -q
git add .
git commit -q -m 'AutoVless v3: turbo clean-IP engine, multi-protocol, VPS ready' || true
git branch -M main
git remote remove origin 2>/dev/null || true
git remote add origin "$REPO"
echo 'When asked:  username = arjeyproject   |   password = your ghp_... token'
git push -u origin main --force
