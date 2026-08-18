# -*- coding: utf-8 -*-
"""AutoVless v3 | SQLite layer (thread-safe, WAL)"""
import json
import sqlite3
import threading
import time

from config import DB_PATH

_lock = threading.Lock()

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


def _conn():
    c = sqlite3.connect(DB_PATH, timeout=30, check_same_thread=False)
    c.execute('PRAGMA journal_mode=WAL')
    c.execute('PRAGMA synchronous=NORMAL')
    return c


def init():
    with _lock, _conn() as c:
        c.execute(USERS)
        c.execute(EVENTS)
        c.commit()


def touch(user_id, username=None):
    now = time.time()
    with _lock, _conn() as c:
        c.execute('INSERT OR IGNORE INTO users (user_id, created_at, updated_at) '
                  'VALUES (?,?,?)', (user_id, now, now))
        if username:
            c.execute('UPDATE users SET username=? WHERE user_id=?', (username, user_id))
        c.commit()


def update(user_id, **kw):
    if not kw:
        return
    kw['updated_at'] = time.time()
    keys = list(kw.keys())
    sets = ','.join(k + '=?' for k in keys)
    vals = [kw[k] for k in keys] + [user_id]
    now = time.time()
    with _lock, _conn() as c:
        c.execute('INSERT OR IGNORE INTO users (user_id, created_at, updated_at) '
                  'VALUES (?,?,?)', (user_id, now, now))
        c.execute('UPDATE users SET ' + sets + ' WHERE user_id=?', vals)
        c.commit()


def get(user_id):
    with _lock, _conn() as c:
        c.row_factory = sqlite3.Row
        row = c.execute('SELECT * FROM users WHERE user_id=?', (user_id,)).fetchone()
        return dict(row) if row else None


def lang_of(user_id):
    row = get(user_id)
    return (row or {}).get('lang') or 'fa'


def operator_of(user_id):
    row = get(user_id)
    return (row or {}).get('operator') or 'auto'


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
    with _lock, _conn() as c:
        c.row_factory = sqlite3.Row
        row = c.execute('SELECT * FROM users WHERE sub_token=?', (token,)).fetchone()
        return dict(row) if row else None


def clear_panel(user_id):
    update(user_id, api_token=None, account_id=None, worker_name=None, user_uuid=None,
           subdomain=None, worker_host=None, custom_host=None, zone_id=None,
           proxyip=None, probe_token=None, sub_token=None, sub_b64=None,
           links_json=None, best_address=None, best_port=None, best_latency=None)


def all_panels():
    with _lock, _conn() as c:
        c.row_factory = sqlite3.Row
        rows = c.execute('SELECT * FROM users WHERE api_token IS NOT NULL '
                         'AND worker_host IS NOT NULL').fetchall()
        return [dict(r) for r in rows]


def log_event(user_id, kind, seconds=None, detail=''):
    with _lock, _conn() as c:
        c.execute('INSERT INTO events VALUES (?,?,?,?,?)',
                  (time.time(), user_id, kind, seconds, detail[:200]))
        c.execute('DELETE FROM events WHERE ts < ?', (time.time() - 14 * 86400,))
        c.commit()


def counters():
    with _lock, _conn() as c:
        users = c.execute('SELECT COUNT(*) FROM users').fetchone()[0]
        panels = c.execute('SELECT COUNT(*) FROM users WHERE api_token IS NOT NULL').fetchone()[0]
        builds = c.execute("SELECT COUNT(*) FROM events WHERE kind='build'").fetchone()[0]
        avg = c.execute("SELECT AVG(seconds) FROM events WHERE kind='build' "
                        'AND ts > ?', (time.time() - 7 * 86400,)).fetchone()[0]
        ping = c.execute('SELECT AVG(best_latency) FROM users WHERE best_latency IS NOT NULL'
                         ).fetchone()[0]
    return {'users': users, 'panels': panels, 'builds': builds,
            'avg_build': round(avg or 0, 1), 'avg_ping': round(ping or 0, 1)}
