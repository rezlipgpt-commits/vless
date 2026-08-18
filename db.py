# -*- coding: utf-8 -*-
"""AutoVless v4 | SQLite layer (thread-safe, WAL, pooled + cached).

API کاملا مثل قبل است، فقط چند برابر سریع‌تر:
  * اتصال پایدار per-thread (sqlpool) به جای connect در هر کوئری
  * کش رمی ردیف کاربر → lang_of / operator_of / panel_of / links_of
    که در هر کلیک دکمه سه بار «SELECT *» می‌زدند، الان از رم می‌خوانند
  * touch حداکثر هر ۵ دقیقه یک بار می‌نویسد، نه در هر کلیک
  * ایندکس روی sub_token و api_token و events(kind, ts)
  * پاکسازی جدول events هر ۶ ساعت، نه در هر رویداد (قبلا هر لاگ یک
    DELETE با اسکن کامل جدول بود)
"""
import json
import threading
import time

import sqlpool as sp

ROW_TTL = 20.0        # عمر کش ردیف کاربر (ثانیه)
TOUCH_TTL = 300.0     # حداقل فاصله‌ی دو نوشتن touch برای یک کاربر
COUNTERS_TTL = 15.0
PRUNE_EVERY = 6 * 3600

_mem = {}
_mem_lock = threading.Lock()
_touched = {}
_counters = {'ts': 0.0, 'v': None}
_prune = {'ts': 0.0}
_cols = set()

USERS = '''CREATE TABLE IF NOT EXISTS users (
    user_id      INTEGER PRIMARY KEY,
    username     TEXT,
    lang         TEXT DEFAULT 'fa',
    operator     TEXT DEFAULT 'auto',
    api_token    TEXT,
    account_id   TEXT,
    worker_name  TEXT,
    user_uuid    TEXT,
    subdomain    TEXT,
    worker_host  TEXT,
    custom_host  TEXT,
    zone_id      TEXT,
    used_cdn     INTEGER DEFAULT 0,
    proxyip      TEXT,
    probe_token  TEXT,
    sub_token    TEXT,
    sub_b64      TEXT,
    links_json   TEXT,
    best_address TEXT,
    best_port    INTEGER,
    best_latency REAL,
    builds       INTEGER DEFAULT 0,
    created_at   REAL,
    updated_at   REAL
)'''

EVENTS = '''CREATE TABLE IF NOT EXISTS events (
    ts REAL, user_id INTEGER, kind TEXT, seconds REAL, detail TEXT
)'''


def _reload_columns():
    global _cols
    try:
        _cols = {r[1] for r in sp.rows('PRAGMA table_info(users)')}
    except Exception:
        _cols = set()


def init():
    with sp.write() as c:
        c.execute(USERS)
        c.execute(EVENTS)
    _reload_columns()
    # مهاجرت امن: ستون banned که پنل ادمین به آن می‌نوشت و وجود نداشت
    if _cols and 'banned' not in _cols:
        try:
            with sp.write() as c:
                c.execute('ALTER TABLE users ADD COLUMN banned INTEGER DEFAULT 0')
        except Exception:
            pass
        _reload_columns()
    for ddl in (
        'CREATE INDEX IF NOT EXISTS idx_users_sub ON users(sub_token)',
        'CREATE INDEX IF NOT EXISTS idx_users_panel ON users(api_token)',
        'CREATE INDEX IF NOT EXISTS idx_events_kind_ts ON events(kind, ts)',
    ):
        try:
            with sp.write() as c:
                c.execute(ddl)
        except Exception:
            pass


def _forget(user_id):
    with _mem_lock:
        _mem.pop(int(user_id), None)
    _counters['ts'] = 0.0


def _remember(user_id, row):
    with _mem_lock:
        if len(_mem) > 5000:
            _mem.clear()
        _mem[int(user_id)] = (time.time(), row)


def _cached(user_id):
    with _mem_lock:
        hit = _mem.get(int(user_id))
    if hit and time.time() - hit[0] < ROW_TTL:
        return hit[1]
    return None


def touch(user_id, username=None):
    """در هر کلیک صدا زده می‌شود؛ پس تا وقتی لازم نیست، اصلا نمی‌نویسد."""
    user_id = int(user_id)
    now = time.time()
    row = _cached(user_id)
    last = _touched.get(user_id, 0)
    if row is not None and now - last < TOUCH_TTL:
        if not username or (row.get('username') or '') == username:
            return
    _touched[user_id] = now
    if len(_touched) > 20000:
        _touched.clear()
    with sp.write() as c:
        c.execute('INSERT OR IGNORE INTO users (user_id, created_at, updated_at) '
                  'VALUES (?,?,?)', (user_id, now, now))
        if username:
            c.execute('UPDATE users SET username=? WHERE user_id=?',
                      (username, user_id))
    _forget(user_id)


def update(user_id, **kw):
    if not kw:
        return
    if _cols:
        kw = {k: v for k, v in kw.items() if k in _cols}
        if not kw:
            return
    user_id = int(user_id)
    kw['updated_at'] = time.time()
    keys = list(kw.keys())
    sets = ','.join(k + '=?' for k in keys)
    vals = [kw[k] for k in keys] + [user_id]
    now = time.time()
    with sp.write() as c:
        c.execute('INSERT OR IGNORE INTO users (user_id, created_at, updated_at) '
                  'VALUES (?,?,?)', (user_id, now, now))
        c.execute('UPDATE users SET ' + sets + ' WHERE user_id=?', vals)
    _forget(user_id)


def get(user_id, fresh=False):
    user_id = int(user_id)
    if not fresh:
        row = _cached(user_id)
        if row is not None:
            return dict(row) if row else None
    r = sp.one('SELECT * FROM users WHERE user_id=?', (user_id,))
    row = dict(r) if r else {}
    _remember(user_id, row)
    return dict(row) if row else None


def lang_of(user_id):
    return (get(user_id) or {}).get('lang') or 'fa'


def operator_of(user_id):
    return (get(user_id) or {}).get('operator') or 'auto'


def panel_of(user_id):
    row = get(user_id)
    if row and row.get('api_token') and row.get('worker_host'):
        return row
    return None


def links_of(user_id):
    row = get(user_id) or {}
    try:
        return json.loads(row.get('links_json') or '[]')
    except Exception:
        return []


def by_sub_token(token):
    r = sp.one('SELECT * FROM users WHERE sub_token=?', (token,))
    return dict(r) if r else None


def clear_panel(user_id):
    update(user_id, api_token=None, account_id=None, worker_name=None, user_uuid=None,
           subdomain=None, worker_host=None, custom_host=None, zone_id=None,
           proxyip=None, probe_token=None, sub_token=None, sub_b64=None,
           links_json=None, best_address=None, best_port=None, best_latency=None)


def all_panels():
    rs = sp.rows('SELECT * FROM users WHERE api_token IS NOT NULL '
                 'AND worker_host IS NOT NULL')
    return [dict(r) for r in rs]


def log_event(user_id, kind, seconds=None, detail=''):
    now = time.time()
    with sp.write() as c:
        c.execute('INSERT INTO events VALUES (?,?,?,?,?)',
                  (now, int(user_id), kind, seconds, (detail or '')[:200]))
        if now - _prune['ts'] > PRUNE_EVERY:
            _prune['ts'] = now
            c.execute('DELETE FROM events WHERE ts < ?', (now - 14 * 86400,))
    _counters['ts'] = 0.0


def counters(fresh=False):
    now = time.time()
    if not fresh and _counters['v'] and now - _counters['ts'] < COUNTERS_TTL:
        return dict(_counters['v'])
    users = sp.scalar('SELECT COUNT(*) FROM users', default=0)
    panels = sp.scalar('SELECT COUNT(*) FROM users WHERE api_token IS NOT NULL',
                       default=0)
    builds = sp.scalar("SELECT COUNT(*) FROM events WHERE kind='build'", default=0)
    avg = sp.scalar("SELECT AVG(seconds) FROM events WHERE kind='build' AND ts > ?",
                    (now - 7 * 86400,), default=0)
    ping = sp.scalar('SELECT AVG(best_latency) FROM users '
                     'WHERE best_latency IS NOT NULL', default=0)
    out = {'users': users, 'panels': panels, 'builds': builds,
           'avg_build': round(avg or 0, 1), 'avg_ping': round(ping or 0, 1)}
    _counters.update(ts=now, v=out)
    return dict(out)
