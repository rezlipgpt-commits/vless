#!/usr/bin/env bash
# =====================================================================
#  AutoVless v3 | one-shot installer for Ubuntu 20.04 / 22.04 / 24.04
#  Usage (as root):  bash scripts/install.sh
#  By ARjey(tm)
# =====================================================================
set -euo pipefail

APP_DIR=/opt/autovless
APP_USER=autovless
LOG_DIR=/var/log/autovless
REPO_DEFAULT=https://github.com/arjeyproject/AutoVless.git

bold() { printf '\033[1m%s\033[0m\n' "$*"; }
ok()   { printf '\033[32m[ok]\033[0m %s\n' "$*"; }
warn() { printf '\033[33m[!!]\033[0m %s\n' "$*"; }

if [ "$(id -u)" -ne 0 ]; then
  echo 'Run as root:  sudo bash scripts/install.sh'
  exit 1
fi

bold '==> 1/8  system packages'
export DEBIAN_FRONTEND=noninteractive
apt-get update -y
apt-get install -y python3 python3-venv python3-pip git curl ca-certificates \
  build-essential libjpeg-dev zlib1g-dev tzdata ufw
ok 'packages installed'

bold '==> 2/8  kernel + limits tuning (fast parallel scanning)'
cat > /etc/sysctl.d/99-autovless.conf <<EOF
net.ipv4.ip_local_port_range = 10240 65535
net.ipv4.tcp_fin_timeout = 15
net.ipv4.tcp_tw_reuse = 1
net.core.somaxconn = 4096
net.ipv4.tcp_max_syn_backlog = 8192
net.ipv4.tcp_syncookies = 1
fs.file-max = 2097152
EOF
sysctl --system >/dev/null 2>&1 || true
if ! grep -q 'autovless nofile' /etc/security/limits.conf 2>/dev/null; then
cat >> /etc/security/limits.conf <<EOF
# autovless nofile
* soft nofile 1048576
* hard nofile 1048576
root soft nofile 1048576
root hard nofile 1048576
EOF
fi
ok 'sysctl + ulimits applied'

bold '==> 3/8  service user'
id -u "$APP_USER" >/dev/null 2>&1 || useradd -r -m -d /home/$APP_USER -s /usr/sbin/nologin "$APP_USER"
mkdir -p "$LOG_DIR"
chown -R "$APP_USER:$APP_USER" "$LOG_DIR"
ok "user $APP_USER ready"

bold '==> 4/8  application files'
SRC_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
mkdir -p "$APP_DIR"
if [ "$SRC_DIR" != "$APP_DIR" ]; then
  if [ -f "$SRC_DIR/main.py" ]; then
    cp -r "$SRC_DIR"/. "$APP_DIR"/
    ok "copied from $SRC_DIR"
  else
    REPO="${REPO:-$REPO_DEFAULT}"
    git clone "$REPO" "$APP_DIR" || (cd "$APP_DIR" && git pull)
    ok "cloned $REPO"
  fi
fi
cd "$APP_DIR"

bold '==> 5/8  python virtualenv'
python3 -m venv venv
./venv/bin/pip install --upgrade pip wheel >/dev/null
./venv/bin/pip install -r requirements.txt
ok 'dependencies installed'

bold '==> 6/8  .env'
if [ ! -f .env ]; then
  cp .env.example .env
  warn 'a fresh .env was created. FILL IT NOW:  nano /opt/autovless/.env'
else
  ok '.env already exists, keeping it'
fi
chmod 600 .env
chown -R "$APP_USER:$APP_USER" "$APP_DIR"

bold '==> 7/8  firewall'
WEB_PORT=$(grep -E '^WEB_PORT=' .env | cut -d= -f2 | tr -d ' \r' || true)
WEB_PORT=${WEB_PORT:-8080}
ufw allow OpenSSH >/dev/null 2>&1 || true
ufw allow "$WEB_PORT"/tcp >/dev/null 2>&1 || true
yes | ufw enable >/dev/null 2>&1 || true
ok "ssh + $WEB_PORT/tcp allowed"

bold '==> 8/8  systemd service'
cp systemd/autovless.service /etc/systemd/system/autovless.service
systemctl daemon-reload
systemctl enable autovless >/dev/null 2>&1 || true
ok 'service installed'

cat <<EOF

=====================================================================
  AutoVless v3 installed at $APP_DIR
=====================================================================
  1) fill your keys:   nano $APP_DIR/.env
  2) sanity check:     cd $APP_DIR && ./venv/bin/python main.py --doctor
  3) start:            systemctl start autovless
  4) live logs:        journalctl -u autovless -f
  5) health page:      http://SERVER_IP:$WEB_PORT/health

  By ARjey(tm)
=====================================================================
EOF
