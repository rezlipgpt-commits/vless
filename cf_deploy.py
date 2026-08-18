# -*- coding: utf-8 -*-
"""AutoVless v4 | Cloudflare Worker deployment.

نکات حیاتی که حفظ شده:
  * compatibility_date اجباری است، وگرنه cloudflare:sockets در رانتایم نیست.
  * UUID / PROXYIP / TROJAN از طریق bindings تزریق می‌شوند.
  * موتور کش می‌شود.

v4: تمام تماس‌های API از یک Session مشترک با keep-alive رد می‌شوند (حدف دست دادن
    TLS تکراری در هر مرحله‌ی ساخت) و prewarm() موتور را همان اول بالا می‌آورد
    تا اولین کاربر منتطر دانلود ۲۰۰ کیلوبایتی سورس ورکر نماند.
"""
import json
import re
import threading
import time

from netutils import SESSION

from config import CF_COMPAT_DATE, ENGINE_TTL, ENGINE_URL, WARMUP_DELAY, WARMUP_TRIES

CF = 'https://api.cloudflare.com/client/v4'
COMPAT_FLAGS = ['nodejs_compat']

ENGINE_MIRRORS = [
    ENGINE_URL,
    'https://raw.githubusercontent.com/zizifn/edgetunnel/main/src/worker-vless.js',
    'https://cdn.jsdelivr.net/gh/zizifn/edgetunnel@main/src/worker-vless.js',
    'https://raw.githubusercontent.com/sonzaiekkusu/EDtunnel/main/_worker.js',
    'https://cdn.jsdelivr.net/gh/sonzaiekkusu/EDtunnel@main/_worker.js',
]

_engine = {'code': None, 'src': None, 'ts': 0, 'trojan': False}
_engine_lock = threading.Lock()


def _err(res):
    try:
        return res.json().get('errors', [{'message': res.text}])[0]['message']
    except Exception:
        return (res.text or '')[:200]


def _h(token, json_ct=True):
    h = {'Authorization': 'Bearer ' + token}
    if json_ct:
        h['Content-Type'] = 'application/json'
    return h


def _download_engine():
    last = 'no mirror reachable'
    for url in [u for u in ENGINE_MIRRORS if u]:
        try:
            r = SESSION.get(url, timeout=20)
            if r.status_code != 200 or len(r.text) < 5000:
                last = url + ' -> HTTP ' + str(r.status_code)
                continue
            code = r.text
            if 'cloudflare:sockets' not in code or 'export default' not in code:
                last = url + ' -> not a vless worker module'
                continue
            return code, url, None
        except Exception as e:
            last = url + ' -> ' + str(e)[:80]
    return None, None, last


def fetch_engine(force=False):
    """موتور ورکر با کش حافظه‌ای."""
    with _engine_lock:
        fresh = _engine['code'] and (time.time() - _engine['ts'] < ENGINE_TTL)
        if fresh and not force:
            return _engine['code'], _engine['src'], None
        code, src, err = _download_engine()
        if err:
            if _engine['code']:
                return _engine['code'], _engine['src'], None
            return None, None, err
        _engine.update(code=code, src=src, ts=time.time(),
                       trojan=('trojan' in code.lower()))
        return code, src, None


def prewarm():
    """دانلود موتور در پس‌زمینه، قبل از اولین درخواست کاربر."""
    try:
        fetch_engine()
    except Exception:
        pass


def engine_supports_trojan():
    return bool(_engine.get('trojan'))


def inject(code, user_uuid, proxyip, trojan_password=None):
    out = code
    for pat in [r"let\s+userID\s*=\s*['\"][^'\"]*['\"]",
                r"const\s+userID\s*=\s*['\"][^'\"]*['\"]",
                r"let\s+userIDs\s*=\s*['\"][^'\"]*['\"]"]:
        out, n = re.subn(pat, "let userID = '" + user_uuid + "'", out, count=1)
        if n:
            break
    if user_uuid not in out:
        return None, 'UUID injection failed (upstream format changed)'
    if proxyip:
        out2, n2 = re.subn(r"let\s+proxyIP\s*=\s*['\"][^'\"]*['\"]",
                           "let proxyIP = '" + proxyip + "'", out, count=1)
        if n2 == 0:
            out2, n2 = re.subn(r"const\s+proxyIP\s*=\s*['\"][^'\"]*['\"]",
                               "const proxyIP = '" + proxyip + "'", out, count=1)
        out = out2
    if trojan_password:
        for pat in [r"let\s+trojanPassword\s*=\s*['\"][^'\"]*['\"]",
                    r"let\s+password\s*=\s*['\"][^'\"]*['\"]"]:
            out, n = re.subn(pat, "let trojanPassword = '" + trojan_password + "'",
                             out, count=1)
            if n:
                break
    return out, None


def upload_worker(token, account_id, worker_name, code, user_uuid, proxyip,
                  probe_tok='', trojan_password=''):
    metadata = {
        'main_module': 'worker.js',
        'compatibility_date': CF_COMPAT_DATE,
        'compatibility_flags': COMPAT_FLAGS,
        'bindings': [
            {'type': 'plain_text', 'name': 'UUID', 'text': user_uuid},
            {'type': 'plain_text', 'name': 'PROXYIP', 'text': proxyip or ''},
            {'type': 'plain_text', 'name': 'PROBE_TOKEN', 'text': probe_tok or ''},
            {'type': 'plain_text', 'name': 'TROJAN_PASSWORD',
             'text': trojan_password or ''},
        ],
    }
    files = {
        'metadata': (None, json.dumps(metadata), 'application/json'),
        'worker.js': ('worker.js', code.encode('utf-8'),
                      'application/javascript+module'),
    }
    url = CF + '/accounts/' + account_id + '/workers/scripts/' + worker_name
    try:
        res = SESSION.put(url, headers=_h(token, False), files=files, timeout=60)
    except Exception as e:
        return False, 'upload error: ' + str(e)[:120]
    ok = res.status_code == 200 and res.json().get('success')
    return (True, None) if ok else (False, _err(res))


def delete_worker(token, account_id, worker_name):
    url = CF + '/accounts/' + account_id + '/workers/scripts/' + worker_name
    try:
        res = SESSION.delete(url, headers=_h(token), timeout=30)
        return res.status_code in (200, 204), None
    except Exception as e:
        return False, str(e)[:120]


def enable_workers_dev(token, account_id, worker_name):
    url = (CF + '/accounts/' + account_id + '/workers/scripts/' + worker_name
           + '/subdomain')
    try:
        res = SESSION.post(url, headers=_h(token), json={'enabled': True}, timeout=20)
    except Exception as e:
        return False, str(e)[:120]
    ok = res.status_code == 200 and res.json().get('success')
    return (True, None) if ok else (False, _err(res))


def get_account_id(token):
    try:
        r = SESSION.get(CF + '/accounts', headers=_h(token), timeout=20)
    except Exception as e:
        return None, 'network: ' + str(e)[:100]
    if r.status_code != 200 or not r.json().get('success'):
        return None, 'invalid token'
    res = r.json().get('result', [])
    if not res:
        return None, 'token has no account access'
    return res[0]['id'], None


def get_zones(token):
    try:
        r = SESSION.get(CF + '/zones?status=active&per_page=50', headers=_h(token),
                        timeout=20)
        if r.status_code == 200 and r.json().get('success'):
            return r.json().get('result', [])
    except Exception:
        pass
    return []


def ensure_subdomain(token, account_id, seed):
    url = CF + '/accounts/' + account_id + '/workers/subdomain'
    try:
        r = SESSION.get(url, headers=_h(token), timeout=20)
        if r.status_code == 200:
            sub = (r.json().get('result') or {}).get('subdomain')
            if sub:
                return sub, None
        r = SESSION.put(url, headers=_h(token),
                        json={'subdomain': 'av-' + seed[:8]}, timeout=20)
        if r.status_code == 200 and r.json().get('success'):
            return (r.json().get('result') or {}).get('subdomain'), None
    except Exception as e:
        return None, str(e)[:120]
    return None, 'could not allocate a workers.dev subdomain'


def attach_custom_domain(token, account_id, worker_name, zone_id, hostname):
    url = CF + '/accounts/' + account_id + '/workers/domains'
    body = {'environment': 'production', 'hostname': hostname,
            'service': worker_name, 'zone_id': zone_id}
    try:
        res = SESSION.put(url, headers=_h(token), json=body, timeout=30)
    except Exception as e:
        return False, str(e)[:120]
    ok = res.status_code in (200, 201) and res.json().get('success')
    return (True, None) if ok else (False, _err(res))


def wait_hostname_ready(hostname, tries=None, delay=None, path='/'):
    """دامنه‌ی تازه‌ی ورکر به DNS + گواهی لبه نیاز دارد."""
    import netutils as nu
    tries = tries or WARMUP_TRIES
    delay = delay if delay is not None else WARMUP_DELAY
    for i in range(tries):
        r = nu.probe_endpoint(hostname, 443, hostname, True, path, timeout=2.5)
        if r:
            return True
        time.sleep(delay if i > 1 else 1.0)
    return False
