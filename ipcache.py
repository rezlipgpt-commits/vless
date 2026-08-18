# -*- coding: utf-8 -*-
"""AutoVless v4 | Warm clean-IP cache.

منطق مثل قبل: یک دیمن پس‌زمینه آی‌پی‌های لبه‌ی کلودفلر را با /cdn-cgi/trace
تست می‌کند و استخر گرم نگه می‌دارد. تفاوت نسخه v4 فقط سرعت و مصرف منابع است:

  1) نوشتن دسته‌ای: قبلا برای هر نتیجه یک اتصال جدید + یک تراکنش +
     یک «DELETE ... WHERE fail_streak>=3» با اسکن کامل جدول اجرا می‌شد.
     در هر دور تا ۵۰۰ بار! الان همه در یک تراکنش انجام می‌شود.
  2) کش کوتاه‌مدت روی best() و stats() چون در هر ساخت لینک و هر کلیک
     «وضعیت» صدا زده می‌شوند.
  3) بودجه و فاصله‌ی دورها تطبیقی شد: وقتی استخر پر است، اسکن سبک‌تر و
     دیرتر اجرا می‌شود تا CPU برای پاسخ‌دهی ربات آزاد بماند.
"""
import threading
import time

import netutils as nu
import sqlpool as sp
from config import (CACHE_BUDGET, CACHE_KEEP, CACHE_REFRESH_SEC, CACHE_TARGET,
                    SCAN_WORKERS, TARGET_PING_MS)

_state = {'at': 0, 'tested': 0, 'alive': 0, 'passed': 0, 'cycles': 0,
          'best_ms': None, 'seconds': 0}
_memo = {}
_memo_lock = threading.Lock()
BEST_TTL = 5.0
STATS_TTL = 8.0

SCHEMA = '''CREATE TABLE IF NOT EXISTS cleanips (
    address TEXT, port INTEGER, colo TEXT,
    ms REAL, tcp_ms REAL, score REAL DEFAULT 0.5,
    ok_count INTEGER DEFAULT 0, fail_streak INTEGER DEFAULT 0,
    last_ok REAL DEFAULT 0, last_check REAL DEFAULT 0,
    PRIMARY KEY (address, port))'''


def _memo_get(key, ttl):
    with _memo_lock:
        hit = _memo.get(key)
    if hit and time.time() - hit[0] < ttl:
        return hit[1]
    return None


def _memo_put(key, value):
    with _memo_lock:
        if len(_memo) > 200:
            _memo.clear()
        _memo[key] = (time.time(), value)
    return value


def init():
    with sp.write() as c:
        c.execute(SCHEMA)
    for ddl in ('CREATE INDEX IF NOT EXISTS idx_clean_ms ON cleanips(ms)',
                'CREATE INDEX IF NOT EXISTS idx_clean_pick ON cleanips(score, ms)'):
        try:
            with sp.write() as c:
                c.execute(ddl)
        except Exception:
            pass


def record_many(items):
    """items: iterable of (address, port, ok, ms, tcp_ms, colo) - یک تراکنش."""
    rowsin = []
    for it in items or ():
        try:
            a, p, ok, ms, tcp, colo = it
            rowsin.append((str(a), int(p), bool(ok), ms, tcp, colo or ''))
        except Exception:
            continue
    if not rowsin:
        return 0
    now = time.time()
    addrs = list({r[0] for r in rowsin})
    prev = {}
    c = sp.conn()
    for k in range(0, len(addrs), 300):
        chunk = addrs[k:k + 300]
        q = ('SELECT address, port, score, ok_count, fail_streak FROM cleanips '
             'WHERE address IN (' + ','.join('?' * len(chunk)) + ')')
        try:
            for r in c.execute(q, chunk):
                prev[(r[0], r[1])] = (r[2], r[3], r[4])
        except Exception:
            pass
    ins, upd = [], []
    for a, p, ok, ms, tcp, colo in rowsin:
        score, okc, streak = prev.get((a, p), (0.5, 0, 0))
        score = 0.65 * (score if score is not None else 0.5) + 0.35 * (1.0 if ok else 0.0)
        okc = (okc or 0) + 1 if ok else (okc or 0)
        streak = 0 if ok else (streak or 0) + 1
        ins.append((a, p))
        upd.append((colo, ms, tcp, round(score, 4), okc, streak,
                    now if ok else 0, now, a, p))
    with sp.write() as w:
        w.executemany('INSERT OR IGNORE INTO cleanips (address, port) VALUES (?,?)', ins)
        w.executemany('UPDATE cleanips SET colo=COALESCE(NULLIF(?,""), colo), ms=?, '
                      'tcp_ms=?, score=?, ok_count=?, fail_streak=?, last_ok=?, '
                      'last_check=? WHERE address=? AND port=?', upd)
        w.execute('DELETE FROM cleanips WHERE fail_streak >= 3')
    with _memo_lock:
        _memo.clear()
    return len(rowsin)


def record(address, port, ok, ms=None, tcp_ms=None, colo=''):
    return record_many([(address, port, ok, ms, tcp_ms, colo)])


def best(limit=120, max_ms=None, ports=None):
    key = ('best', int(limit), max_ms, tuple(ports) if ports else None)
    hit = _memo_get(key, BEST_TTL)
    if hit is not None:
        return [dict(x) for x in hit]
    q = 'SELECT address, port, colo, ms FROM cleanips WHERE score > 0.4 '
    args = []
    if max_ms:
        q += 'AND ms IS NOT NULL AND ms <= ? '
        args.append(max_ms)
    if ports:
        q += 'AND port IN (' + ','.join('?' * len(ports)) + ') '
        args.extend([int(p) for p in ports])
    q += 'ORDER BY ms ASC LIMIT ?'
    args.append(int(limit))
    try:
        out = [{'address': r[0], 'port': r[1], 'colo': r[2], 'ms': r[3]}
               for r in sp.rows(q, args)]
    except Exception:
        out = []
    _memo_put(key, out)
    return [dict(x) for x in out]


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
    hit = _memo_get('stats', STATS_TTL)
    if hit is not None:
        out = dict(hit)
        out.update(cycles=_state['cycles'], last_at=_state['at'])
        return out
    try:
        total = sp.scalar('SELECT COUNT(*) FROM cleanips', default=0)
        alive = sp.scalar('SELECT COUNT(*) FROM cleanips WHERE score>0.4', default=0)
        fast = sp.scalar('SELECT COUNT(*) FROM cleanips WHERE score>0.4 AND ms<=?',
                         (TARGET_PING_MS,), default=0)
        bms = sp.scalar('SELECT MIN(ms) FROM cleanips WHERE score>0.4')
        colos = sp.rows('SELECT colo, COUNT(*) FROM cleanips WHERE score>0.4 '
                        'AND colo IS NOT NULL AND colo != "" GROUP BY colo '
                        'ORDER BY COUNT(*) DESC LIMIT 6')
    except Exception:
        total = alive = fast = 0
        bms, colos = None, []
    out = {'total': total, 'alive': alive, 'fast': fast,
           'best_ms': round(bms, 1) if bms else None,
           'colos': [{'colo': a, 'n': b} for a, b in colos]}
    _memo_put('stats', out)
    out = dict(out)
    out.update(cycles=_state['cycles'], last_at=_state['at'])
    return out


def _prune():
    try:
        with sp.write() as c:
            c.execute('DELETE FROM cleanips WHERE rowid NOT IN ('
                      'SELECT rowid FROM cleanips ORDER BY score DESC, ms ASC LIMIT ?)',
                      (CACHE_KEEP,))
    except Exception:
        pass


def cycle(budget=None, ports=None):
    """یک دور کامل: برداشت کاندید + تست موازی trace + ثبت دسته‌ای نتایج."""
    s = stats()
    hot = (s.get('fast') or 0)
    if budget is None:
        budget = CACHE_BUDGET if hot < 120 else max(12, CACHE_BUDGET // 3)
    target = CACHE_TARGET if hot < 120 else max(80, CACHE_TARGET // 3)
    ports = ports or [443, 8443, 2053, 2087]
    seeds = best_addresses(limit=40)
    pool = nu.build_candidate_pool(max_random=target, seeds=seeds)

    wide = 60 if hot < 120 else 20
    jobs = []
    for i, a in enumerate(pool):
        jobs.append((a, 443))
        if i < wide:
            for p in ports:
                if p != 443:
                    jobs.append((a, p))
    for r in best(limit=60):
        jobs.append((r['address'], r['port']))

    t0 = time.time()
    results = nu._race(nu.trace_probe, jobs, want=target, budget=budget,
                       workers=SCAN_WORKERS)
    record_many([(r['address'], r['port'], True, r['ms'], r['tcp_ms'], r['colo'])
                 for r in results])
    _state['cycles'] += 1
    if _state['cycles'] % 5 == 1:
        _prune()
    s = stats()
    _state.update(at=time.time(), tested=len(jobs), alive=len(results),
                  passed=len(results), best_ms=s['best_ms'],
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
        try:
            fast = stats().get('fast') or 0
        except Exception:
            fast = 0
        nap = CACHE_REFRESH_SEC
        if fast >= 200:
            nap = CACHE_REFRESH_SEC * 4
        elif fast >= 80:
            nap = CACHE_REFRESH_SEC * 2
        time.sleep(max(30, nap))


def start_daemon():
    init()
    t = threading.Thread(target=_loop, daemon=True, name='ipcache')
    t.start()
    return t
