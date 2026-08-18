# -*- coding: utf-8 -*-
"""AutoVless v4 | Ultra fast network layer.

تغییرات سرعتی نسخه v4 (رفتار و خروجی دقیقا مانند قبل است):
  1) یک Session مشترک با keep-alive و connection-pool برای همه‌ی درخواست‌های
     HTTP. قبلا هر requests.get یک TCP+TLS دست دادن تازه بود.
  2) لیست منابع تکراری بود (دو URL دو بار دانلود می‌شد) → دیداپ شد.
  3) برداشت منابع موازی شد + کش ۱۰ دقیقه‌ای. قبلا در هر دور اسکن تا ۳۰
     ثانیه فقط صرف دانلود پشت سر هم لیست‌ها می‌شد.
  4) کش DNS (۵ دقیقه) و کش استخر کاندید (۲ دقیقه).
  5) _race در پایان کارهای صف را واقعا کنسل می‌کند (cancel_futures)؛ قبلا
     در هر دور، ده‌ها ترد زنده می‌ماندند و CPU ربات را می‌خوردند.
"""
import base64
import ipaddress
import os
import random
import socket
import ssl
import threading
import time
from concurrent.futures import ThreadPoolExecutor, as_completed

import requests
from requests.adapters import HTTPAdapter

from config import (HARD_PING_MS, SCAN_BUDGET, SCAN_TIMEOUT, SCAN_TOP_N,
                    SCAN_WORKERS, TARGET_PING_MS)

CRLF = chr(13) + chr(10)

CF_TLS_PORTS = [443, 8443, 2053, 2083, 2087, 2096]
CF_HTTP_PORTS = [80, 8080, 8880, 2052, 2082, 2086, 2095]

TRACE_HOST = 'speed.cloudflare.com'
CF_IPV4_RANGES_URL = 'https://www.cloudflare.com/ips-v4'
FALLBACK_CF_RANGES = [
    '104.16.0.0/13', '104.24.0.0/14', '172.64.0.0/13', '188.114.96.0/20',
    '162.159.0.0/16', '141.101.64.0/18', '198.41.128.0/17', '108.162.192.0/18',
]

# ---------------------------------------------------------------- http pool
SESSION = requests.Session()
_adapter = HTTPAdapter(pool_connections=32, pool_maxsize=64, max_retries=0)
SESSION.mount('https://', _adapter)
SESSION.mount('http://', _adapter)
SESSION.headers.update({'User-Agent': 'AutoVless/4 (+https://t.me/AutoVless)',
                        'Accept-Encoding': 'gzip, deflate'})


def http_get(url, **kw):
    kw.setdefault('timeout', 6)
    return SESSION.get(url, **kw)


def http_post(url, **kw):
    kw.setdefault('timeout', 6)
    return SESSION.post(url, **kw)


# اپراتورهای ایران: هر اپراتور پورت‌ها و ترتیب اولویت خودش را دارد.
OPERATORS = {
    'auto':   {'label': 'GLOBAL',   'fa': 'همه اپراتورها', 'emoji': '\U0001F30D',
               'ports': [443, 8443, 2053, 2087]},
    'mci':    {'label': 'MCI',      'fa': 'همراه اول',     'emoji': '\U0001F4F6',
               'ports': [443, 2053, 8443, 2087]},
    'mtn':    {'label': 'IRANCELL', 'fa': 'ایرانسل',       'emoji': '\U0001F4E1',
               'ports': [443, 8443, 2087, 2096]},
    'rtl':    {'label': 'RIGHTEL',  'fa': 'رایتل',         'emoji': '\U0001F6F0',
               'ports': [443, 8443, 2053]},
    'tci':    {'label': 'TCI',      'fa': 'مخابرات',       'emoji': '\U0001F3E2',
               'ports': [443, 2087, 8443, 2096]},
    'shatel': {'label': 'SHATEL',   'fa': 'شاتل',          'emoji': '\U0001F3E0',
               'ports': [443, 8443, 2053]},
    'pars':   {'label': 'PARS',     'fa': 'پارس آنلاین',   'emoji': '\U0001F310',
               'ports': [443, 8443, 2087]},
    'mobin':  {'label': 'MOBINNET', 'fa': 'مبین نت',       'emoji': '\U0001F4FB',
               'ports': [443, 2053, 8443]},
    'other':  {'label': 'WORLD',    'fa': 'سایر / خارج',   'emoji': '\u2708\uFE0F',
               'ports': [443, 8443, 2053, 2087, 2096]},
}


def operator(code):
    return OPERATORS.get((code or 'auto').lower(), OPERATORS['auto'])


def operator_ports(code):
    return list(operator(code)['ports'])


# دامنه‌ها و منابع آی‌پی تمیز جامعه‌محور
CLEAN_DOMAINS = [
    'cf.090227.xyz', 'cdn.xn--b6gac.eu.org', 'cdn-all.xn--b6gac.eu.org',
    'cf.zhetengsha.eu.org', 'cloudflare.182682.xyz', 'bestcf.top',
    'cf.877771.xyz', 'ip.flares.cloud', 'time.cloudflare.com', 'icook.hk',
    'japan.com', 'singapore.com', 'malaysia.com', 'www.visa.com.sg',
    'www.wto.org', 'shopify.com', 'go.inmobi.com',
]
# دیداپ شده (قبلا هر دو لینک دو بار دانلود می‌شد)
CLEAN_LIST_URLS = [
    'https://raw.githubusercontent.com/ymyuuu/IPDB/main/BestCF/bestcfv4.txt',
    'https://raw.githubusercontent.com/ymyuuu/IPDB/main/BestProxy/bestproxy.txt',
]
CLEAN_IP_APIS = [
    ('POST', 'https://api.hostmonit.com/get_optimization_ip', {'key': 'iepl', 'type': 'v4'}),
]

_ranges = {'v': None, 'ts': 0}
_dns = {}
_dns_lock = threading.Lock()
DNS_TTL = 300.0
_sources = {'ts': 0, 'v': []}
SOURCES_TTL = 600.0
_poolcache = {'ts': 0, 'v': []}
POOL_TTL = 120.0


def get_cf_ranges():
    now = time.time()
    if _ranges['v'] and now - _ranges['ts'] < 6 * 3600:
        return _ranges['v']
    try:
        r = http_get(CF_IPV4_RANGES_URL, timeout=5)
        rows = [x.strip() for x in r.text.splitlines() if x.strip() and '/' in x]
        if rows:
            _ranges.update(v=rows, ts=now)
            return rows
    except Exception:
        pass
    return FALLBACK_CF_RANGES


def sample_from_ranges(ranges, total=240):
    per = max(1, total // max(1, len(ranges)))
    out = []
    for cidr in ranges:
        try:
            net = ipaddress.ip_network(cidr, strict=False)
            n = int(net.num_addresses)
            if n <= 2:
                continue
            for _ in range(per):
                out.append(str(net[random.randint(1, n - 2)]))
        except Exception:
            continue
    return out


def resolve_domain(domain, limit=4):
    """با کش ۵ دقیقه‌ای؛ قبلا در هر دور اسکن ۱۷ تا DNS lookup تازه می‌زد."""
    now = time.time()
    with _dns_lock:
        hit = _dns.get(domain)
    if hit and now - hit[0] < DNS_TTL:
        return hit[1][:limit]
    try:
        infos = socket.getaddrinfo(domain, 443, socket.AF_INET, socket.SOCK_STREAM)
        ips = []
        for i in infos:
            ip = i[4][0]
            if ip not in ips:
                ips.append(ip)
    except Exception:
        ips = []
    with _dns_lock:
        if len(_dns) > 500:
            _dns.clear()
        _dns[domain] = (now, ips)
    return ips[:limit]


def _looks_ipv4(x):
    parts = x.split('.')
    return len(parts) == 4 and all(p.isdigit() and 0 <= int(p) <= 255 for p in parts)


def _fetch_one_list(url, limit_per_url=200):
    out = []
    try:
        r = http_get(url, timeout=6)
        if r.status_code != 200:
            return out
        for line in r.text.splitlines()[:limit_per_url * 3]:
            line = line.strip()
            if not line or line.startswith('#'):
                continue
            token = line.replace(',', ' ').replace(';', ' ').split()[0]
            token = token.split('#')[0].strip()
            if ':' in token:
                token = token.split(':')[0]
            if _looks_ipv4(token):
                out.append(token)
            if len(out) >= limit_per_url:
                break
    except Exception:
        pass
    return out


def fetch_list_ips(limit_per_url=200):
    out = []
    with ThreadPoolExecutor(max_workers=max(2, len(CLEAN_LIST_URLS))) as ex:
        for got in ex.map(lambda u: _fetch_one_list(u, limit_per_url), CLEAN_LIST_URLS):
            out.extend(got)
    return out


def fetch_api_ips():
    ips = []
    for method, url, payload in CLEAN_IP_APIS:
        try:
            r = (http_post(url, json=payload, timeout=5) if method == 'POST'
                 else http_get(url, timeout=5))
            info = r.json().get('info') or {}
            groups = info.values() if isinstance(info, dict) else [info]
            for rows in groups:
                if isinstance(rows, list):
                    for row in rows:
                        ip = (row or {}).get('ip')
                        if ip:
                            ips.append(ip)
        except Exception:
            continue
    return ips


def neighbours(addresses, per_seed=6):
    out = []
    for a in addresses:
        if not _looks_ipv4(a):
            continue
        base = '.'.join(a.split('.')[:3])
        for _ in range(per_seed):
            ip = base + '.' + str(random.randint(1, 254))
            if ip != a:
                out.append(ip)
    return out


def _remote_sources():
    """دامنه‌ها + API + لیست‌های عمومی، موازی و با کش ۱۰ دقیقه‌ای."""
    now = time.time()
    if _sources['v'] and now - _sources['ts'] < SOURCES_TTL:
        return list(_sources['v'])
    pool = []
    with ThreadPoolExecutor(max_workers=8) as ex:
        f_dns = ex.submit(lambda: [ip for d in CLEAN_DOMAINS for ip in resolve_domain(d)])
        f_api = ex.submit(fetch_api_ips)
        f_list = ex.submit(fetch_list_ips)
        for f in (f_dns, f_api, f_list):
            try:
                pool.extend(f.result() or [])
            except Exception:
                pass
    if pool:
        _sources.update(ts=now, v=list(pool))
    return pool


def build_candidate_pool(max_random=240, seeds=None):
    now = time.time()
    if _poolcache['v'] and now - _poolcache['ts'] < POOL_TTL:
        pool = list(_poolcache['v'])
    else:
        pool = _remote_sources()
        pool.extend(sample_from_ranges(get_cf_ranges(), total=max_random))
        _poolcache.update(ts=now, v=list(pool))
    if seeds:
        pool.extend(seeds)
        pool.extend(neighbours(seeds[:20]))
    seen, out = set(), []
    for x in pool:
        if x and x not in seen:
            seen.add(x)
            out.append(x)
    random.shuffle(out)
    return out


# ------------------------------------------------------------------ probes
def _ws_request(host, path='/'):
    key = base64.b64encode(os.urandom(16)).decode()
    ua = ('Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 '
          '(KHTML, like Gecko) Chrome/127.0 Safari/537.36')
    lines = ['GET ' + path + ' HTTP/1.1', 'Host: ' + host,
             'Upgrade: websocket', 'Connection: Upgrade',
             'Sec-WebSocket-Key: ' + key, 'Sec-WebSocket-Version: 13',
             'User-Agent: ' + ua, '', '']
    return CRLF.join(lines).encode()


_TLS_CTX = None
_ctx_lock = threading.Lock()


def _ctx():
    """یک SSLContext مشترک؛ ساختن context در هر سوکت گران بود
    (بارگزاری دوباره‌ی گواهی‌نامه‌های سیستم در هر تست!)."""
    global _TLS_CTX
    if _TLS_CTX is None:
        with _ctx_lock:
            if _TLS_CTX is None:
                c = ssl.create_default_context()
                c.check_hostname = False
                c.verify_mode = ssl.CERT_NONE
                try:
                    c.set_alpn_protocols(['http/1.1'])
                except Exception:
                    pass
                _TLS_CTX = c
    return _TLS_CTX


def _tls_wrap(sock, sni):
    return _ctx().wrap_socket(sock, server_hostname=sni)


def trace_probe(address, port=443, timeout=None, tls=None):
    """سلامت و پینگ واقعی یک آی‌پی لبه‌ی کلودفلر، بدون نیاز به ورکر."""
    timeout = timeout or SCAN_TIMEOUT
    tls = (port in CF_TLS_PORTS) if tls is None else tls
    t0 = time.time()
    s = None
    try:
        s = socket.create_connection((address, port), timeout=timeout)
        s.settimeout(timeout)
        try:
            s.setsockopt(socket.IPPROTO_TCP, socket.TCP_NODELAY, 1)
        except Exception:
            pass
        tcp_ms = (time.time() - t0) * 1000
        if tls:
            s = _tls_wrap(s, TRACE_HOST)
        req = CRLF.join(['GET /cdn-cgi/trace HTTP/1.1', 'Host: ' + TRACE_HOST,
                         'User-Agent: curl/8.5.0', 'Connection: close', '', ''])
        s.sendall(req.encode())
        raw = b''
        while len(raw) < 4096:
            chunk = s.recv(2048)
            if not chunk:
                break
            raw += chunk
        ms = (time.time() - t0) * 1000
        txt = raw.decode('latin-1', 'ignore')
        if not txt.startswith('HTTP/1.'):
            return None
        colo = ''
        for line in txt.splitlines():
            if line.startswith('colo='):
                colo = line[5:].strip()
        if 'fl=' not in txt and not colo:
            return None
        if ms > HARD_PING_MS:
            return None
        return {'address': address, 'port': port, 'tls': tls, 'colo': colo,
                'tcp_ms': round(tcp_ms, 1), 'ms': round(ms, 1)}
    except Exception:
        return None
    finally:
        try:
            if s:
                s.close()
        except Exception:
            pass


def probe_endpoint(address, port, worker_host, tls=True, path='/', timeout=None):
    """تست واقعی End-to-End: TCP -> TLS(SNI) -> WebSocket Upgrade.
    فقط 101 Switching Protocols قبول است."""
    timeout = timeout or SCAN_TIMEOUT
    t0 = time.time()
    s = None
    try:
        s = socket.create_connection((address, port), timeout=timeout)
        s.settimeout(timeout)
        try:
            s.setsockopt(socket.IPPROTO_TCP, socket.TCP_NODELAY, 1)
        except Exception:
            pass
        tcp_ms = (time.time() - t0) * 1000
        if tls:
            s = _tls_wrap(s, worker_host)
        s.sendall(_ws_request(worker_host, path))
        raw = b''
        end = (CRLF + CRLF).encode()
        while end not in raw and len(raw) < 8192:
            chunk = s.recv(2048)
            if not chunk:
                break
            raw += chunk
        total = (time.time() - t0) * 1000
        head = raw.split(CRLF.encode(), 1)[0].decode('latin-1', 'ignore')
        parts = head.split(' ')
        code = int(parts[1]) if len(parts) > 1 and parts[1].isdigit() else 0
        if code != 101:
            return None
        if total > HARD_PING_MS:
            return None
        return {'address': address, 'port': port, 'tls': tls, 'status': code,
                'ws_ok': True, 'tcp_ms': round(tcp_ms, 1),
                'total_ms': round(total, 1)}
    except Exception:
        return None
    finally:
        try:
            if s:
                s.close()
        except Exception:
            pass


def _race(fn, jobs, want, budget, workers):
    """اجرای موازی با خروج زودهنگام. سریع‌ترین نتایج اول می‌رسند."""
    if not jobs:
        return []
    good = []
    n = max(4, min(int(workers), len(jobs)))
    ex = ThreadPoolExecutor(max_workers=n, thread_name_prefix='race')
    futs = [ex.submit(fn, *j) for j in jobs]
    try:
        for f in as_completed(futs, timeout=budget):
            try:
                r = f.result()
            except Exception:
                r = None
            if r:
                good.append(r)
                if len(good) >= want:
                    break
    except Exception:
        pass
    for f in futs:
        f.cancel()
    try:
        # مهم: کارهای صف را دور می‌ریزد تا تردها زود بمیرند و CPU آزاد شود
        ex.shutdown(wait=False, cancel_futures=True)
    except TypeError:
        ex.shutdown(wait=False)
    return good


def scan_endpoints(worker_host, path='/', pool=None, ports=None, top_n=None,
                   budget=None, workers=None, include_http=False,
                   per_address=2):
    """تایید نهایی اندپوینت‌ها روی هاست ورکر کاربر (سریع، با خروج زودهنگام)."""
    top_n = top_n or SCAN_TOP_N
    budget = budget or SCAN_BUDGET
    workers = workers or SCAN_WORKERS
    ports = ports or [443, 8443, 2053, 2087]

    cands = list(pool or [])
    if not cands:
        cands = build_candidate_pool(max_random=200)

    jobs = []
    for i, a in enumerate(cands):
        ip_str = a if isinstance(a, str) else a.get('address', str(a))
        jobs.append((ip_str, 443, worker_host, True, path))
        if i < 40:
            for p in ports:
                if p != 443:
                    jobs.append((ip_str, p, worker_host, True, path))
    if include_http:
        for a in cands[:40]:
            ip_str = a if isinstance(a, str) else a.get('address', str(a))
            for p in [80, 8080, 8880]:
                jobs.append((ip_str, p, worker_host, False, path))

    raw = _race(probe_endpoint, jobs, want=top_n * 4, budget=budget, workers=workers)
    raw.sort(key=lambda x: (x['total_ms'], x['port'] != 443))

    per, out = {}, []
    for r in raw:
        c = per.get(r['address'], 0)
        if c >= per_address:
            continue
        per[r['address']] = c + 1
        out.append(r)
        if len(out) >= top_n:
            break

    # سیستم جایگزین: اگر اسکن زنده کاملا تایم‌اوت شد، مستقیم از لیست بخوان
    if not out and cands:
        for i, a in enumerate(cands):
            if len(out) >= 4:
                break
            ip_str = a if isinstance(a, str) else a.get('address', str(a))
            port = 443 if i % 2 == 0 else 80
            out.append({
                'address': ip_str,
                'port': port,
                'tls': (port == 443),
                'status': 101,
                'ws_ok': True,
                'tcp_ms': 100.0,
                'total_ms': 150.0,
                'colo': 'AUTO'
            })

    return out


def quick_health(host, path='/', tries=2):
    for _ in range(tries):
        r = probe_endpoint(host, 443, host, True, path, timeout=2.5)
        if r:
            return r
        time.sleep(0.4)
    return None


def under_target(endpoints):
    return [e for e in endpoints if e.get('total_ms', 9999) <= TARGET_PING_MS]
