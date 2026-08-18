# -*- coding: utf-8 -*-
"""AutoVless v4 | Self-healing ProxyIP pool.

منطق دقیقا مانند قبل است (برداشت → تست محلی → تایید از داخل ورکر).
تفاوت v4 فقط هزینه‌ی اجرا است:
  * قبلا harvest برای هر ردیف یک upsert می‌زد = تا ۱۶۰۰ اتصال و تراکنش
    در هر دور! الان همه در یک تراکنش دسته‌ای.
  * نتایج verify هم دسته‌ای ثبت می‌شوند (قبلا هر نتیجه یک DELETE با اسکن کامل).
  * دانلود لیست‌ها موازی + Session مشترک + کش ۵ دقیقه‌ای.
  * بوت دیگر بلاک نمی‌کند؛ ربات فوری بالا می‌آید و گرم شدن در پس‌زمینه.
"""
import random
import socket
import ssl
import threading
import time
from concurrent.futures import ThreadPoolExecutor, as_completed

import netutils as nu
import sqlpool as sp
from config import (PROXYIP_MIN_HEALTHY, PROXYIP_POOL, PROXYIP_REFRESH_SEC,
                    PROXYIP_TIMEOUT, PROXYIP_WORKERS)

CRLF = chr(13) + chr(10)
VERIFY_TARGETS = ['www.cloudflare.com', 'icook.hk', 'www.visa.com.sg']
PORTS = [443, 8443, 2053, 2087]
MAX_FAILS = 3

_memo = {}
_memo_lock = threading.Lock()
BEST_TTL = 5.0
STATS_TTL = 8.0
_lists = {'ts': 0, 'v': []}
LISTS_TTL = 300.0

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


def _drop_memo():
    with _memo_lock:
        _memo.clear()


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
    for ddl in ('CREATE INDEX IF NOT EXISTS idx_px_pick ON proxyips(worker_ok, score, latency)',
                'CREATE INDEX IF NOT EXISTS idx_px_check ON proxyips(last_check)'):
        try:
            with sp.write() as c:
                c.execute(ddl)
        except Exception:
            pass
    if PROXYIP_POOL:
        batch = []
        for item in PROXYIP_POOL.replace(chr(10), ',').split(','):
            item = item.strip()
            if not item:
                continue
            h, _, p = item.partition(':')
            batch.append((h, int(p) if p.isdigit() else 443, 'env'))
        upsert_many(batch)


def upsert_many(entries):
    """entries: iterable of (host, port, source) - همه در یک تراکنش."""
    rows = []
    seen = set()
    now = time.time()
    for e in entries or ():
        try:
            h, p, src = e
            h = str(h).strip()
            p = int(p)
        except Exception:
            continue
        if not h or (h, p) in seen:
            continue
        seen.add((h, p))
        rows.append((h, p, src, now))
    if not rows:
        return 0
    with sp.write() as c:
        c.executemany('INSERT OR IGNORE INTO proxyips (host, port, source, first_seen) '
                      'VALUES (?,?,?,?)', rows)
    _drop_memo()
    return len(rows)


def upsert(host, port, source):
    return upsert_many([(host, port, source)])


def record_many(items):
    """items: iterable of (host, port, local_ok, latency, worker_ok)."""
    data = []
    for it in items or ():
        try:
            h, p, ok, lat, wok = it
            data.append((str(h), int(p), bool(ok), lat, wok))
        except Exception:
            continue
    if not data:
        return 0
    now = time.time()
    hosts = list({d[0] for d in data})
    prev = {}
    c = sp.conn()
    for k in range(0, len(hosts), 300):
        chunk = hosts[k:k + 300]
        q = ('SELECT host, port, score, ok_count, fail_streak, worker_ok FROM proxyips '
             'WHERE host IN (' + ','.join('?' * len(chunk)) + ')')
        try:
            for r in c.execute(q, chunk):
                prev[(r[0], r[1])] = (r[2], r[3], r[4], r[5])
        except Exception:
            pass
    ins, upd = [], []
    for h, p, ok, lat, wok_in in data:
        score, okc, streak, wok = prev.get((h, p), (0.5, 0, 0, 0))
        score = 0.7 * (score if score is not None else 0.5) + 0.3 * (1.0 if ok else 0.0)
        okc = (okc or 0) + 1 if ok else (okc or 0)
        streak = 0 if ok else (streak or 0) + 1
        if wok_in is not None:
            wok = 1 if wok_in else 0
            if wok_in:
                score = min(1.0, score + 0.25)
        ins.append((h, p, now))
        upd.append((round(score, 4), lat, okc, streak, 1 if ok else 0,
                    wok or 0, now, h, p))
    with sp.write() as w:
        w.executemany('INSERT OR IGNORE INTO proxyips (host, port, first_seen) '
                      'VALUES (?,?,?)', ins)
        w.executemany('UPDATE proxyips SET score=?, latency=COALESCE(?, latency), '
                      'ok_count=?, fail_streak=?, local_ok=?, worker_ok=?, last_check=? '
                      'WHERE host=? AND port=?', upd)
        w.execute('DELETE FROM proxyips WHERE fail_streak>=? AND worker_ok=0',
                  (MAX_FAILS,))
    _drop_memo()
    return len(data)


def record(host, port, local_ok, latency=None, worker_ok=None):
    return record_many([(host, port, local_ok, latency, worker_ok)])


def best(limit=3, require_worker_ok=False):
    key = ('best', int(limit), bool(require_worker_ok))
    hit = _memo_get(key, BEST_TTL)
    if hit is not None:
        return [dict(x) for x in hit]
    q = ('SELECT host, port, score, latency FROM proxyips WHERE score>0.35 '
         'AND fail_streak<2 ')
    if require_worker_ok:
        q += 'AND worker_ok=1 '
    q += 'ORDER BY worker_ok DESC, score DESC, latency ASC LIMIT ?'
    try:
        out = [{'host': r[0], 'port': r[1], 'score': r[2], 'ms': r[3]}
               for r in sp.rows(q, (int(limit),))]
    except Exception:
        out = []
    _memo_put(key, out)
    return [dict(x) for x in out]


def stats():
    hit = _memo_get('stats', STATS_TTL)
    if hit is not None:
        return dict(hit)
    try:
        t = sp.scalar('SELECT COUNT(*) FROM proxyips', default=0)
        h = sp.scalar('SELECT COUNT(*) FROM proxyips WHERE score>0.35 '
                      'AND fail_streak<2', default=0)
        w = sp.scalar('SELECT COUNT(*) FROM proxyips WHERE worker_ok=1', default=0)
        ms = sp.scalar('SELECT MIN(latency) FROM proxyips WHERE fail_streak<2')
    except Exception:
        t = h = w = 0
        ms = None
    out = {'total': t, 'healthy': h, 'worker_verified': w,
           'best_ms': round(ms or 0, 1)}
    _memo_put('stats', out)
    return dict(out)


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


def _fetch_list(url):
    out = []
    try:
        r = nu.http_get(url, timeout=8)
        if r.status_code != 200:
            return out
        for line in r.text.splitlines()[:400]:
            e = _parse_entry(line)
            if e:
                out.append((e[0], e[1], 'list'))
    except Exception:
        pass
    return out


def harvest_lists():
    now = time.time()
    if _lists['v'] and now - _lists['ts'] < LISTS_TTL:
        entries = list(_lists['v'])
    else:
        entries = []
        with ThreadPoolExecutor(max_workers=max(2, len(LIST_URLS))) as ex:
            for got in ex.map(_fetch_list, LIST_URLS):
                entries.extend(got or [])
        if entries:
            _lists.update(ts=now, v=list(entries))
    return upsert_many(entries)


def harvest_dns():
    entries = []

    def res(d):
        try:
            return [i[4][0] for i in socket.getaddrinfo(
                d, 443, socket.AF_INET, socket.SOCK_STREAM)]
        except Exception:
            return []

    with ThreadPoolExecutor(max_workers=16) as ex:
        for ips in ex.map(res, SEED_DOMAINS):
            for ip in set(ips):
                entries.append((ip, 443, 'dns'))
    for d in SEED_DOMAINS:
        entries.append((d, 443, 'seed'))
    return upsert_many(entries)


def harvest_neighbours(per_seed=12):
    entries = []
    for s in best(limit=8):
        parts = s['host'].split('.')
        if len(parts) != 4 or not all(p.isdigit() for p in parts):
            continue
        base = '.'.join(parts[:3])
        for _ in range(per_seed):
            ip = base + '.' + str(random.randint(1, 254))
            if ip != s['host']:
                entries.append((ip, 443, 'neighbour'))
    return upsert_many(entries)


def harvest_ports():
    entries = []
    for s in best(limit=10):
        for p in PORTS:
            if p != s['port']:
                entries.append((s['host'], p, 'port-expand'))
    return upsert_many(entries)


def harvest_all():
    return harvest_lists() + harvest_dns() + harvest_neighbours() + harvest_ports()


_VCTX = None
_vlock = threading.Lock()


def _verify_ctx():
    global _VCTX
    if _VCTX is None:
        with _vlock:
            if _VCTX is None:
                _VCTX = ssl.create_default_context()
    return _VCTX


def verify_local(host, port=443, timeout=None, target=None):
    timeout = timeout or PROXYIP_TIMEOUT
    target = target or random.choice(VERIFY_TARGETS)
    t0 = time.time()
    s = None
    try:
        s = socket.create_connection((host, int(port)), timeout=timeout)
        s.settimeout(timeout)
        s = _verify_ctx().wrap_socket(s, server_hostname=target)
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
    try:
        rows = [(r[0], r[1]) for r in sp.rows(
            'SELECT host, port FROM proxyips ORDER BY last_check ASC LIMIT ?',
            (int(limit),))]
    except Exception:
        rows = []
    if not rows:
        return {'tested': 0, 'passed': 0, 'seconds': 0}
    good = 0
    results = []
    t0 = time.time()
    ex = ThreadPoolExecutor(max_workers=max(4, min(max_workers, len(rows))),
                            thread_name_prefix='pxv')
    futs = {ex.submit(verify_local, h, p): (h, p) for h, p in rows}
    try:
        for f in as_completed(futs, timeout=budget):
            h, p = futs[f]
            try:
                ms = f.result()
            except Exception:
                ms = None
            results.append((h, p, ms is not None, ms, None))
            if ms is not None:
                good += 1
    except Exception:
        pass
    for f in futs:
        f.cancel()
    try:
        ex.shutdown(wait=False, cancel_futures=True)
    except TypeError:
        ex.shutdown(wait=False)
    record_many(results)
    return {'tested': len(rows), 'passed': good,
            'seconds': round(time.time() - t0, 1)}


def verify_via_worker(worker_host, probe_token, candidates=None, timeout=20):
    cands = candidates or best(limit=16)
    if not cands:
        return {'tested': 0, 'passed': 0}
    spec = ','.join(c['host'] + ':' + str(c['port']) for c in cands)
    url = 'https://' + worker_host + '/' + probe_token + '/tcp'
    try:
        r = nu.http_get(url, params={'t': spec}, timeout=timeout)
        if r.status_code != 200:
            return {'tested': 0, 'passed': 0,
                    'error': 'probe HTTP ' + str(r.status_code)}
        data = r.json()
    except Exception as e:
        return {'tested': 0, 'passed': 0, 'error': str(e)[:120]}
    passed = 0
    batch = []
    for item in data.get('results', []):
        host = item.get('host')
        if not host:
            continue
        ok = bool(item.get('ok'))
        batch.append((host, item.get('port', 443), ok, item.get('ms'), ok))
        if ok:
            passed += 1
    record_many(batch)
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
    try:
        with sp.write() as c:
            c.execute('INSERT OR REPLACE INTO pool_history VALUES (?,?,?,?,?,?,?)',
                      (round(time.time()), s['total'], s['healthy'],
                       s['worker_verified'], harvested, tested, passed))
            c.execute('DELETE FROM pool_history WHERE ts < ?',
                      (time.time() - 7 * 86400,))
    except Exception:
        pass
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
    try:
        return [dict(zip(keys, r)) for r in sp.rows(q, (int(limit),))]
    except Exception:
        return []


def sources():
    q = ('SELECT COALESCE(source, "?"), COUNT(*), '
         'SUM(CASE WHEN score>0.35 AND fail_streak<2 THEN 1 ELSE 0 END), '
         'SUM(worker_ok) FROM proxyips GROUP BY source ORDER BY COUNT(*) DESC')
    try:
        return [{'source': r[0], 'total': r[1], 'healthy': r[2] or 0,
                 'worker_ok': r[3] or 0} for r in sp.rows(q)]
    except Exception:
        return []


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


def warm():
    """گرم کردن اولیه (از پس‌زمینه صدا زده می‌شود، بوت را معطل نمی‌کند)."""
    try:
        if stats()['healthy'] < PROXYIP_MIN_HEALTHY:
            harvest_all()
            verify_pool_local(limit=300, budget=15)
    except Exception:
        pass


def _loop(boot_warm=True):
    init()
    if boot_warm:
        warm()
    while True:
        try:
            cycle()
        except Exception:
            pass
        nap = PROXYIP_REFRESH_SEC
        try:
            if stats()['worker_verified'] >= max(4, PROXYIP_MIN_HEALTHY // 2):
                nap = int(PROXYIP_REFRESH_SEC * 1.5)
        except Exception:
            pass
        time.sleep(max(60, nap))


def start_daemon(boot_blocking=False):
    """پیش‌فرض غیرمسدودکننده است: ربات فوری بالا می‌آید."""
    init()
    if boot_blocking:
        warm()
    t = threading.Thread(target=_loop, kwargs={'boot_warm': not boot_blocking},
                         daemon=True, name='proxyip')
    t.start()
    return t
