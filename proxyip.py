# -*- coding: utf-8 -*-
"""AutoVless v3 | Self-healing ProxyIP pool.

ProxyIP همان رله‌ای است که ورکر ترافیک را از آن بیرون می‌فرستد. سرعت و
پینگ نهایی کاربر بیشتر از هر چیزی به سالم بودن همین رله وابسته است. این
ماژول روی VPS شما یک دیمن دارد که:
  1) از چند لیست عمومی + DNS + همسایه‌های آی‌پی‌های موفق برداشت می‌کند
  2) محلی (از VPS) تست TLS واقعی می‌گیرد
  3) قاضی نهایی: از داخل ورکرِ کاربر تست می‌کند (verify_via_worker)
  4) هر رله‌ای که ۳ بار پشت‌سرهم بیفتد حذف می‌شود
"""
import os
import random
import socket
import sqlite3
import ssl
import threading
import time
from concurrent.futures import ThreadPoolExecutor, as_completed

import requests

from config import (DB_PATH, PROXYIP_MIN_HEALTHY, PROXYIP_POOL,
                    PROXYIP_REFRESH_SEC, PROXYIP_TIMEOUT, PROXYIP_WORKERS)

CRLF = chr(13) + chr(10)
VERIFY_TARGETS = ['www.cloudflare.com', 'icook.hk', 'www.visa.com.sg']
PORTS = [443, 8443, 2053, 2087]
MAX_FAILS = 3

_lock = threading.Lock()

SEED_DOMAINS = [
    'proxyip.fxxk.dedyn.io', 'proxyip.multi.fxxk.dedyn.io',
    'proxyip.aliyun.fxxk.dedyn.io', 'proxyip.oracle.fxxk.dedyn.io',
    'proxyip.digitalocean.fxxk.dedyn.io', 'proxyip.vultr.fxxk.dedyn.io',
    'cdn.xn--b6gac.eu.org', 'bpb.yousef.isegaro.com',
    'edgetunnel.anycast.eu.org', 'ts.hpc.tw', 'proxyip.cmliussss.net',
]

LIST_URLS = [
    'https://raw.githubusercontent.com/ircfspace/proxyip/main/proxyip.txt',
    'https://raw.githubusercontent.com/ircfspace/proxyip/main/ipv4.txt',
    'https://raw.githubusercontent.com/NiREvil/vless/main/sub/proxyip.txt',
    'https://raw.githubusercontent.com/ymyuuu/IPDB/main/proxy/proxyip.txt',
]


def _conn():
    c = sqlite3.connect(DB_PATH, timeout=30)
    c.execute('PRAGMA journal_mode=WAL')
    return c


def init():
    with _lock, _conn() as c:
        c.execute('''CREATE TABLE IF NOT EXISTS proxyips (
            host TEXT, port INTEGER, source TEXT,
            score REAL DEFAULT 0.5, latency REAL,
            ok_count INTEGER DEFAULT 0, fail_streak INTEGER DEFAULT 0,
            local_ok INTEGER DEFAULT 0, worker_ok INTEGER DEFAULT 0,
            last_check REAL DEFAULT 0, first_seen REAL DEFAULT 0,
            PRIMARY KEY (host, port))''')
        c.execute('''CREATE TABLE IF NOT EXISTS pool_history (
            ts REAL PRIMARY KEY, total INTEGER, healthy INTEGER,
            worker_ok INTEGER, harvested INTEGER, tested INTEGER, passed INTEGER)''')
        c.commit()
    if PROXYIP_POOL:
        for item in PROXYIP_POOL.replace(chr(10), ',').split(','):
            item = item.strip()
            if not item:
                continue
            h, _, p = item.partition(':')
            upsert(h, int(p) if p.isdigit() else 443, 'env')


def upsert(host, port, source):
    with _lock, _conn() as c:
        c.execute('INSERT OR IGNORE INTO proxyips (host, port, source, first_seen) '
                  'VALUES (?,?,?,?)', (host, int(port), source, time.time()))
        c.commit()


def record(host, port, local_ok, latency=None, worker_ok=None):
    now = time.time()
    with _lock, _conn() as c:
        row = c.execute('SELECT score, ok_count, fail_streak, worker_ok FROM '
                        'proxyips WHERE host=? AND port=?', (host, int(port))).fetchone()
        score, okc, streak, wok = row if row else (0.5, 0, 0, 0)
        score = 0.7 * score + 0.3 * (1.0 if local_ok else 0.0)
        okc = okc + 1 if local_ok else okc
        streak = 0 if local_ok else streak + 1
        if worker_ok is not None:
            wok = 1 if worker_ok else 0
            if worker_ok:
                score = min(1.0, score + 0.25)
        c.execute('INSERT OR IGNORE INTO proxyips (host, port, first_seen) '
                  'VALUES (?,?,?)', (host, int(port), now))
        c.execute('UPDATE proxyips SET score=?, latency=COALESCE(?, latency), '
                  'ok_count=?, fail_streak=?, local_ok=?, worker_ok=?, last_check=? '
                  'WHERE host=? AND port=?',
                  (round(score, 4), latency, okc, streak, 1 if local_ok else 0,
                   wok, now, host, int(port)))
        c.execute('DELETE FROM proxyips WHERE fail_streak>=? AND worker_ok=0',
                  (MAX_FAILS,))
        c.commit()


def best(limit=3, require_worker_ok=False):
    q = ('SELECT host, port, score, latency FROM proxyips WHERE score>0.35 '
         'AND fail_streak<2 ')
    if require_worker_ok:
        q += 'AND worker_ok=1 '
    q += 'ORDER BY worker_ok DESC, score DESC, latency ASC LIMIT ?'
    with _lock, _conn() as c:
        return [{'host': r[0], 'port': r[1], 'score': r[2], 'ms': r[3]}
                for r in c.execute(q, (int(limit),)).fetchall()]


def stats():
    with _lock, _conn() as c:
        t = c.execute('SELECT COUNT(*) FROM proxyips').fetchone()[0]
        h = c.execute('SELECT COUNT(*) FROM proxyips WHERE score>0.35 '
                      'AND fail_streak<2').fetchone()[0]
        w = c.execute('SELECT COUNT(*) FROM proxyips WHERE worker_ok=1').fetchone()[0]
        ms = c.execute('SELECT MIN(latency) FROM proxyips WHERE fail_streak<2'
                       ).fetchone()[0]
    return {'total': t, 'healthy': h, 'worker_verified': w,
            'best_ms': round(ms or 0, 1)}


def _parse_entry(line):
    line = line.strip()
    if not line or line.startswith('#'):
        return None
    line = line.split('#')[0].split(',')[0].strip()
    port = 443
    if line.count(':') == 1:
        host, _, p = line.partition(':')
        if p.isdigit():
            port = int(p)
        line = host
    if not line or ' ' in line:
        return None
    return line, port


def harvest_lists():
    found = 0
    for url in LIST_URLS:
        try:
            r = requests.get(url, timeout=8)
            if r.status_code != 200:
                continue
            for line in r.text.splitlines()[:400]:
                e = _parse_entry(line)
                if e:
                    upsert(e[0], e[1], 'list')
                    found += 1
        except Exception:
            continue
    return found


def harvest_dns():
    found = 0

    def res(d):
        try:
            return [i[4][0] for i in socket.getaddrinfo(
                d, 443, socket.AF_INET, socket.SOCK_STREAM)]
        except Exception:
            return []

    with ThreadPoolExecutor(max_workers=16) as ex:
        for ips in ex.map(res, SEED_DOMAINS):
            for ip in set(ips):
                upsert(ip, 443, 'dns')
                found += 1
    for d in SEED_DOMAINS:
        upsert(d, 443, 'seed')
    return found


def harvest_neighbours(per_seed=12):
    found = 0
    for s in best(limit=8):
        parts = s['host'].split('.')
        if len(parts) != 4 or not all(p.isdigit() for p in parts):
            continue
        base = '.'.join(parts[:3])
        for _ in range(per_seed):
            ip = base + '.' + str(random.randint(1, 254))
            if ip != s['host']:
                upsert(ip, 443, 'neighbour')
                found += 1
    return found


def harvest_ports():
    found = 0
    for s in best(limit=10):
        for p in PORTS:
            if p != s['port']:
                upsert(s['host'], p, 'port-expand')
                found += 1
    return found


def harvest_all():
    return harvest_lists() + harvest_dns() + harvest_neighbours() + harvest_ports()


def verify_local(host, port=443, timeout=None, target=None):
    timeout = timeout or PROXYIP_TIMEOUT
    target = target or random.choice(VERIFY_TARGETS)
    t0 = time.time()
    s = None
    try:
        s = socket.create_connection((host, int(port)), timeout=timeout)
        s.settimeout(timeout)
        ctx = ssl.create_default_context()
        ctx.check_hostname = True
        s = ctx.wrap_socket(s, server_hostname=target)
        req = CRLF.join(['GET / HTTP/1.1', 'Host: ' + target,
                         'User-Agent: curl/8.5.0', 'Connection: close', '', ''])
        s.sendall(req.encode())
        raw = b''
        while len(raw) < 1200:
            chunk = s.recv(600)
            if not chunk:
                break
            raw += chunk
        ms = round((time.time() - t0) * 1000, 1)
        low = raw.lower()
        if raw.startswith(b'HTTP/1.') and (b'cloudflare' in low or b'cf-ray' in low):
            return ms
        return None
    except Exception:
        return None
    finally:
        try:
            if s:
                s.close()
        except Exception:
            pass


def verify_pool_local(limit=400, max_workers=None, budget=25):
    max_workers = max_workers or PROXYIP_WORKERS
    with _lock, _conn() as c:
        rows = c.execute('SELECT host, port FROM proxyips ORDER BY last_check ASC '
                         'LIMIT ?', (int(limit),)).fetchall()
    good = 0
    t0 = time.time()
    with ThreadPoolExecutor(max_workers=max_workers) as ex:
        futs = {ex.submit(verify_local, h, p): (h, p) for h, p in rows}
        try:
            for f in as_completed(futs, timeout=budget):
                h, p = futs[f]
                try:
                    ms = f.result()
                except Exception:
                    ms = None
                record(h, p, ms is not None, ms)
                if ms is not None:
                    good += 1
        except Exception:
            pass
        for f in futs:
            f.cancel()
    return {'tested': len(rows), 'passed': good,
            'seconds': round(time.time() - t0, 1)}


def verify_via_worker(worker_host, probe_token, candidates=None, timeout=20):
    cands = candidates or best(limit=16)
    if not cands:
        return {'tested': 0, 'passed': 0}
    spec = ','.join(c['host'] + ':' + str(c['port']) for c in cands)
    url = 'https://' + worker_host + '/' + probe_token + '/tcp'
    try:
        r = requests.get(url, params={'t': spec}, timeout=timeout)
        if r.status_code != 200:
            return {'tested': 0, 'passed': 0,
                    'error': 'probe HTTP ' + str(r.status_code)}
        data = r.json()
    except Exception as e:
        return {'tested': 0, 'passed': 0, 'error': str(e)[:120]}
    passed = 0
    for item in data.get('results', []):
        host = item.get('host')
        if not host:
            continue
        ok = bool(item.get('ok'))
        record(host, item.get('port', 443), ok, item.get('ms'), worker_ok=ok)
        if ok:
            passed += 1
    return {'tested': len(data.get('results', [])), 'passed': passed}


def active_string(limit=3):
    rows = best(limit=limit, require_worker_ok=True) or best(limit=limit)
    return ','.join(r['host'] + ':' + str(r['port']) for r in rows)


def ensure_ready(min_healthy=None):
    """اگر استخر سرد است (نصب تازه) یک برداشت و تست فوری انجام بده."""
    min_healthy = min_healthy or PROXYIP_MIN_HEALTHY
    s = stats()
    if s['healthy'] >= min_healthy:
        return active_string()
    harvest_all()
    verify_pool_local(limit=350, budget=18)
    return active_string()


_probe_targets = {}
_last_cycle = {'at': 0, 'harvested': 0, 'local': {}, 'worker': {}}


def register_probe(worker_host, probe_token):
    if worker_host and probe_token:
        _probe_targets[worker_host] = probe_token


def unregister_probe(worker_host):
    _probe_targets.pop(worker_host, None)


def snapshot(harvested=0, tested=0, passed=0):
    s = stats()
    with _lock, _conn() as c:
        c.execute('INSERT OR REPLACE INTO pool_history VALUES (?,?,?,?,?,?,?)',
                  (round(time.time()), s['total'], s['healthy'],
                   s['worker_verified'], harvested, tested, passed))
        c.execute('DELETE FROM pool_history WHERE ts < ?', (time.time() - 7 * 86400,))
        c.commit()
    return s


def cycle():
    s = stats()
    harvested = (harvest_all() if (s['healthy'] < PROXYIP_MIN_HEALTHY or s['total'] < 60)
                 else harvest_dns() + harvest_neighbours())
    local = verify_pool_local()
    worker = {}
    for host, token in list(_probe_targets.items())[:3]:
        worker = verify_via_worker(host, token)
        if worker.get('passed'):
            break
    _last_cycle.update(at=time.time(), harvested=harvested, local=local, worker=worker)
    snapshot(harvested, local.get('tested', 0), local.get('passed', 0))
    return _last_cycle


def relays(limit=25):
    q = ('SELECT host, port, source, score, latency, ok_count, fail_streak, '
         'local_ok, worker_ok, last_check FROM proxyips '
         'ORDER BY worker_ok DESC, score DESC, latency ASC LIMIT ?')
    keys = ('host', 'port', 'source', 'score', 'ms', 'ok_count', 'fail_streak',
            'local_ok', 'worker_ok', 'last_check')
    with _lock, _conn() as c:
        return [dict(zip(keys, r)) for r in c.execute(q, (int(limit),)).fetchall()]


def sources():
    q = ('SELECT COALESCE(source, "?"), COUNT(*), '
         'SUM(CASE WHEN score>0.35 AND fail_streak<2 THEN 1 ELSE 0 END), '
         'SUM(worker_ok) FROM proxyips GROUP BY source ORDER BY COUNT(*) DESC')
    with _lock, _conn() as c:
        return [{'source': r[0], 'total': r[1], 'healthy': r[2] or 0,
                 'worker_ok': r[3] or 0} for r in c.execute(q).fetchall()]


def last_cycle():
    return dict(_last_cycle, **stats())


def report():
    lc = _last_cycle
    nxt = max(0, int(lc['at'] + PROXYIP_REFRESH_SEC - time.time())) if lc['at'] else None
    return {'ts': time.time(), 'pool': stats(),
            'cycle': {'at': lc['at'], 'harvested': lc['harvested'],
                      'local': lc['local'], 'worker': lc['worker'],
                      'next_in': nxt, 'interval': PROXYIP_REFRESH_SEC},
            'stations': len(_probe_targets), 'sources': sources(),
            'relays': relays(), 'active': active_string()}


def _loop():
    init()
    while True:
        try:
            cycle()
        except Exception:
            pass
        time.sleep(PROXYIP_REFRESH_SEC)


def start_daemon(boot_blocking=True):
    init()
    if boot_blocking:
        try:
            if stats()['healthy'] < PROXYIP_MIN_HEALTHY:
                harvest_all()
                verify_pool_local(limit=300, budget=15)
        except Exception:
            pass
    t = threading.Thread(target=_loop, daemon=True, name='proxyip')
    t.start()
    return t
