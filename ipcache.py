# -*- coding: utf-8 -*-
"""AutoVless v3 | Warm clean-IP cache (the reason builds are now seconds)

منطق: یک دیمن در پس‌زمینه‌ی VPS مدام آی‌پی‌های لبه‌ی کلودفلر را با
/cdn-cgi/trace تست می‌کند، پینگ و دیتاسنتر (colo) را ذخیره می‌کند و فقط
موارد زیر آستانه را نگه می‌دارد. وقتی کاربر «ساخت پنل» را می‌زند، هیچ
اسکن سنگینی انجام نمی‌شود؛ فقط سریع‌ترین‌های همین استخر گرم روی هاست
ورکر خودش تایید می‌شوند.
"""
import sqlite3
import threading
import time

from config import (CACHE_BUDGET, CACHE_KEEP, CACHE_REFRESH_SEC, CACHE_TARGET,
                    DB_PATH, SCAN_WORKERS, TARGET_PING_MS)
import netutils as nu

_lock = threading.Lock()
_state = {'at': 0, 'tested': 0, 'alive': 0, 'cycles': 0, 'best_ms': None}

SCHEMA = '''CREATE TABLE IF NOT EXISTS cleanips (
    address TEXT, port INTEGER, colo TEXT,
    ms REAL, tcp_ms REAL, score REAL DEFAULT 0.5,
    ok_count INTEGER DEFAULT 0, fail_streak INTEGER DEFAULT 0,
    last_ok REAL DEFAULT 0, last_check REAL DEFAULT 0,
    PRIMARY KEY (address, port))'''


def _conn():
    c = sqlite3.connect(DB_PATH, timeout=30)
    c.execute('PRAGMA journal_mode=WAL')
    return c


def init():
    with _lock, _conn() as c:
        c.execute(SCHEMA)
        c.execute('CREATE INDEX IF NOT EXISTS idx_clean_ms ON cleanips(ms)')
        c.commit()


def record(address, port, ok, ms=None, tcp_ms=None, colo=''):
    now = time.time()
    with _lock, _conn() as c:
        row = c.execute('SELECT score, ok_count, fail_streak FROM cleanips '
                        'WHERE address=? AND port=?', (address, int(port))).fetchone()
        score, okc, streak = row if row else (0.5, 0, 0)
        score = 0.65 * score + 0.35 * (1.0 if ok else 0.0)
        okc = okc + 1 if ok else okc
        streak = 0 if ok else streak + 1
        c.execute('INSERT OR IGNORE INTO cleanips (address, port) VALUES (?,?)',
                  (address, int(port)))
        c.execute('UPDATE cleanips SET colo=COALESCE(NULLIF(?,""), colo), ms=?, '
                  'tcp_ms=?, score=?, ok_count=?, fail_streak=?, last_ok=?, '
                  'last_check=? WHERE address=? AND port=?',
                  (colo, ms, tcp_ms, round(score, 4), okc, streak,
                   now if ok else 0, now, address, int(port)))
        c.execute('DELETE FROM cleanips WHERE fail_streak >= 3')
        c.commit()


def best(limit=120, max_ms=None, ports=None):
    q = 'SELECT address, port, colo, ms FROM cleanips WHERE score > 0.4 '
    args = []
    if max_ms:
        q += 'AND ms IS NOT NULL AND ms <= ? '
        args.append(max_ms)
    if ports:
        q += 'AND port IN (' + ','.join('?' * len(ports)) + ') '
        args.extend([int(p) for p in ports])
    q += 'ORDER BY ms ASC LIMIT ?'
    args.append(limit)
    with _lock, _conn() as c:
        return [{'address': r[0], 'port': r[1], 'colo': r[2], 'ms': r[3]}
                for r in c.execute(q, args).fetchall()]


def best_addresses(limit=120, max_ms=None):
    seen, out = set(), []
    for r in best(limit=limit * 3, max_ms=max_ms):
        if r['address'] not in seen:
            seen.add(r['address'])
            out.append(r['address'])
        if len(out) >= limit:
            break
    return out


def stats():
    with _lock, _conn() as c:
        total = c.execute('SELECT COUNT(*) FROM cleanips').fetchone()[0]
        alive = c.execute('SELECT COUNT(*) FROM cleanips WHERE score>0.4').fetchone()[0]
        fast = c.execute('SELECT COUNT(*) FROM cleanips WHERE score>0.4 AND ms<=?',
                         (TARGET_PING_MS,)).fetchone()[0]
        row = c.execute('SELECT MIN(ms) FROM cleanips WHERE score>0.4').fetchone()
        colos = c.execute('SELECT colo, COUNT(*) FROM cleanips WHERE score>0.4 '
                          'AND colo IS NOT NULL AND colo != "" GROUP BY colo '
                          'ORDER BY COUNT(*) DESC LIMIT 6').fetchall()
    return {'total': total, 'alive': alive, 'fast': fast,
            'best_ms': round(row[0], 1) if row and row[0] else None,
            'colos': [{'colo': a, 'n': b} for a, b in colos],
            'cycles': _state['cycles'], 'last_at': _state['at']}


def _prune():
    with _lock, _conn() as c:
        c.execute('DELETE FROM cleanips WHERE rowid NOT IN ('
                  'SELECT rowid FROM cleanips ORDER BY score DESC, ms ASC LIMIT ?)',
                  (CACHE_KEEP,))
        c.commit()


def cycle(budget=None, ports=None):
    """یک دور کامل: برداشت کاندید + تست موازی trace + ثبت نتیجه."""
    budget = budget or CACHE_BUDGET
    ports = ports or [443, 8443, 2053, 2087]
    seeds = best_addresses(limit=40)
    pool = nu.build_candidate_pool(max_random=CACHE_TARGET, seeds=seeds)

    jobs = []
    for i, a in enumerate(pool):
        jobs.append((a, 443))
        if i < 60:
            for p in ports:
                if p != 443:
                    jobs.append((a, p))
    for r in best(limit=60):
        jobs.append((r['address'], r['port']))

    t0 = time.time()
    results = nu._race(nu.trace_probe, jobs, want=CACHE_TARGET,
                       budget=budget, workers=SCAN_WORKERS)
    for r in results:
        record(r['address'], r['port'], True, r['ms'], r['tcp_ms'], r['colo'])
    _prune()
    s = stats()
    _state.update(at=time.time(), tested=len(jobs), alive=len(results),
                  cycles=_state['cycles'] + 1, best_ms=s['best_ms'],
                  seconds=round(time.time() - t0, 1))
    return dict(_state)


def ensure_warm(min_fast=25, budget=None):
    """اگر استخر سرد است (نصب تازه) یک دور سریع بزن تا اولین کاربر معطل نشود."""
    s = stats()
    if s['fast'] >= min_fast:
        return s
    cycle(budget=budget or 12)
    return stats()


def status():
    return dict(_state, **stats())


def _loop():
    init()
    while True:
        try:
            cycle()
        except Exception:
            pass
        time.sleep(CACHE_REFRESH_SEC)


def start_daemon():
    init()
    t = threading.Thread(target=_loop, daemon=True, name='ipcache')
    t.start()
    return t
