# -*- coding: utf-8 -*-
"""AutoVless v4 | Central configuration.
همه‌ی تنظیمات از متغیرهای محیطی (.env) خوانده می‌شود.
"""
import os

_HERE = os.path.dirname(os.path.abspath(__file__))
_CPU = max(1, os.cpu_count() or 1)


def _s(key, default=''):
    return (os.getenv(key) or default).strip()


def _i(key, default):
    try:
        return int(str(os.getenv(key) or default).strip())
    except Exception:
        return default


def _f(key, default):
    try:
        return float(str(os.getenv(key) or default).strip())
    except Exception:
        return default


def _b(key, default=False):
    v = os.getenv(key)
    if v is None or not str(v).strip():
        return default
    return str(v).strip().lower() in ('1', 'true', 'yes', 'on', 'y')


def _clamp(v, lo, hi):
    try:
        v = int(v)
    except Exception:
        v = lo
    return max(lo, min(hi, v))


def _worker_cap(default_small, default_big):
    return default_small if _CPU <= 2 else default_big


# ---------------- Telegram ----------------
API_ID = _i('API_ID', 0)
API_HASH = _s('API_HASH')
BOT_TOKEN = _s('BOT_TOKEN')
BRAND = _s('BRAND', '@AutoVless')
CHANNEL_ID = _s('CHANNEL_ID', '@AutoVless')
SUPPORT_ID = _s('SUPPORT_ID', '@ArJey')
SIGNATURE = _s('SIGNATURE', 'By ARjey\u2122')
FORCE_JOIN = _b('FORCE_JOIN', True)
ADMINS = [int(x) for x in _s('ADMIN_IDS').replace(' ', '').split(',') if x.isdigit()]

# کانال جوین اجباری دوم
CHANNEL_ID_2 = _s('CHANNEL_ID_2', '@asrnovin_ir')

# ---------------- Web (subscription server) ----------------
PUBLIC_BASE_URL = _s('PUBLIC_BASE_URL').rstrip('/')
WEB_HOST = _s('WEB_HOST', '0.0.0.0')
WEB_PORT = _i('WEB_PORT', 8080)
ENABLE_WEB = _b('ENABLE_WEB', True)

# ---------------- Storage ----------------
DB_PATH = _s('DB_PATH', os.path.join(_HERE, 'autovless.db'))

# ---------------- Scanner (speed knobs) ----------------
# نسخه‌های قبلی این چند مقدار را از env اصلا نمی‌خواندند. الان می‌خوانیم ولی با سقف امن.
_SCAN_WORKERS_DEFAULT = _worker_cap(96, 160)
_PROXY_WORKERS_DEFAULT = _worker_cap(64, 140)

SCAN_WORKERS = _clamp(_i('SCAN_WORKERS', _SCAN_WORKERS_DEFAULT), 24, 320)
SCAN_TIMEOUT = max(0.7, min(8.0, _f('SCAN_TIMEOUT', 4.0)))
SCAN_BUDGET = _clamp(_i('SCAN_BUDGET', 75), 5, 180)
SCAN_TOP_N = _clamp(_i('SCAN_TOP_N', 10), 2, 20)
TARGET_PING_MS = _clamp(_i('TARGET_PING_MS', 700), 80, 2000)
HARD_PING_MS = _clamp(_i('HARD_PING_MS', 1500), 150, 4000)

# ---------------- Clean-IP warm cache (daemon) ----------------
CACHE_REFRESH_SEC = _clamp(_i('CACHE_REFRESH_SEC', 180), 30, 3600)
CACHE_BUDGET = _clamp(_i('CACHE_BUDGET', 90), 6, 180)
CACHE_TARGET = _clamp(_i('CACHE_TARGET', 500), 60, 2000)
CACHE_KEEP = _clamp(_i('CACHE_KEEP', 1200), 100, 5000)

# ---------------- Cloudflare ----------------
CF_COMPAT_DATE = _s('CF_COMPAT_DATE', '2025-05-05')
ENGINE_URL = _s('ENGINE_URL')
ENGINE_TTL = _clamp(_i('ENGINE_TTL', 3600), 60, 86400)
WARMUP_TRIES = _clamp(_i('WARMUP_TRIES', 8), 1, 30)
WARMUP_DELAY = max(0.5, min(15.0, _f('WARMUP_DELAY', 3.0)))

# ---------------- ProxyIP pool ----------------
PROXYIP_POOL = _s('PROXYIP_POOL')
PROXYIP_REFRESH_SEC = _clamp(_i('PROXYIP_REFRESH_SEC', 900), 60, 7200)
PROXYIP_MIN_HEALTHY = _clamp(_i('PROXYIP_MIN_HEALTHY', 8), 2, 64)
PROXYIP_TIMEOUT = max(0.5, min(5.0, _f('PROXYIP_TIMEOUT', 1.5)))
PROXYIP_WORKERS = _clamp(_i('PROXYIP_WORKERS', _PROXY_WORKERS_DEFAULT), 12, 240)

# ---------------- Background daemons ----------------
AUTOHEAL_SEC = _clamp(_i('AUTOHEAL_SEC', 900), 60, 7200)
DEEP_VERIFY = _b('DEEP_VERIFY', True)
ENABLE_TROJAN = _b('ENABLE_TROJAN', True)

# ---------------- Donations ----------------
USDT_TRC20 = _s('USDT_TRC20', 'TQ3FbpDYiKxf8aZtKuxBiWaj9N7LQnQY4F')
BTC_ADDR = _s('BTC_ADDR', 'bc1qcskpuht93n25955qlkz3clh27tfa5njcg6k5t7')
ETH_ADDR = _s('ETH_ADDR', '0xD069E88fB02873D19DD26ADF834b222b1156E8f4')


def missing():
    out = []
    if not API_ID:
        out.append('API_ID')
    if not API_HASH:
        out.append('API_HASH')
    if not BOT_TOKEN:
        out.append('BOT_TOKEN')
    return out
