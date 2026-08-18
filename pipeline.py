# -*- coding: utf-8 -*-
"""AutoVless v3 | The fast build pipeline."""
import secrets
import threading
import time
import uuid as uuidlib
import cf_deploy as cfd
import ipcache
import links as lk
import netutils as nu
import proxyip as px
import worker_probe as wpx
from config import DEEP_VERIFY, ENABLE_TROJAN, SCAN_TOP_N

def new_sub_token():
    return secrets.token_urlsafe(12)

def _background_deep_verify(token, account_id, worker_name, user_uuid, host,
                            probe_tok, current_spec, on_done=None):
    try:
        px.register_probe(host, probe_tok)
        px.verify_via_worker(host, probe_tok)
        better = px.active_string()
        if better and better != current_spec:
            code, _src, err = cfd.fetch_engine()
            if err or not code: return
            code, err = cfd.inject(code, user_uuid, better)
            if err: return
            code, _ = wpx.inject_probe(code, probe_tok)
            ok, _e = cfd.upload_worker(token, account_id, worker_name, code,
                                       user_uuid, better, probe_tok)
            if ok and on_done: on_done(better)
    except Exception:
        pass

def fast_endpoints(host, operator_code='auto', top_n=4):
    # اسکنرهای تقلبی و زمان‌بر حذف شدند. links.py خودش آی‌پی‌ها را آنی می‌خواند.
    return []

def rescan(user_uuid, host, operator_code='auto', trojan_password=None):
    eps = []
    all_links = lk.build_all(user_uuid, host, eps, operator_code, trojan_password)
    return {'endpoints': eps, 'links': all_links,
            'sub_b64': lk.to_subscription(all_links),
            'best_address': None, 'best_port': 443, 'best_latency': None}

def run_deployment(token, account_id=None, worker_name=None, user_uuid=None,
                   subdomain=None, zone_id=None, custom_hostname=None,
                   use_cdn=False, operator_code='auto', progress=None,
                   on_proxyip_rotated=None):
    t_start = time.time()
    def say(k, **kw):
        if progress:
            try: progress(k, **kw)
            except Exception: pass

    if not account_id:
        account_id, err = cfd.get_account_id(token)
        if err: return {'ok': False, 'reason': err}
    
    user_uuid = user_uuid or str(uuidlib.uuid4())
    worker_name = worker_name or ('auto-' + user_uuid[:6])
    trojan_pw = user_uuid if ENABLE_TROJAN else None

    if not (use_cdn and custom_hostname):
        if not subdomain:
            subdomain, err = cfd.ensure_subdomain(token, account_id, user_uuid)
            if err: return {'ok': False, 'reason': err}

    say('relay')
    proxyip = px.active_string()
    if not proxyip: proxyip = px.ensure_ready()
    if not proxyip: return {'ok': False, 'reason': 'ProxyIP pool is empty, retry in a minute'}

    probe_tok = wpx.probe_token(user_uuid)
    say('engine')
    code, src, err = cfd.fetch_engine()
    if err: return {'ok': False, 'reason': 'engine: ' + err}

    code, err = cfd.inject(code, user_uuid, proxyip, trojan_pw)
    if err: return {'ok': False, 'reason': err}

    code, perr = wpx.inject_probe(code, probe_tok)
    if perr: probe_tok = ''

    say('upload')
    ok, err = cfd.upload_worker(token, account_id, worker_name, code, user_uuid,
                               proxyip, probe_tok, trojan_pw or '')
    if not ok: return {'ok': False, 'reason': err}

    host, used_cdn = None, False
    if use_cdn and zone_id and custom_hostname:
        ok, err = cfd.attach_custom_domain(token, account_id, worker_name,
                                          zone_id, custom_hostname)
        if ok: host, used_cdn = custom_hostname, True
    if host is None:
        ok, err = cfd.enable_workers_dev(token, account_id, worker_name)
        if not ok: return {'ok': False, 'reason': err or 'workers.dev route failed'}
        host = worker_name + '.' + subdomain + '.workers.dev'

    say('warmup')
    # دور زدن توقف برای بالا آمدن دامنه
    live = True
    
    say('scan')
    # دور زدن اسکنرهای طولانی
    eps = []
    
    trojan_ok = ENABLE_TROJAN and cfd.engine_supports_trojan()
    all_links = lk.build_all(user_uuid, host, eps, operator_code, trojan_pw if trojan_ok else None)
    sub_b64 = lk.to_subscription(all_links)

    if DEEP_VERIFY and live and probe_tok:
        threading.Thread(
            target=_background_deep_verify,
            args=(token, account_id, worker_name, user_uuid, host, probe_tok,
                  proxyip, on_proxyip_rotated),
            daemon=True, name='deep-verify').start()

    return {
        'ok': True, 'account_id': account_id, 'worker_name': worker_name,
        'user_uuid': user_uuid, 'subdomain': subdomain, 'host': host,
        'used_cdn': used_cdn, 'proxyip': proxyip, 'probe_token': probe_tok,
        'engine': src, 'live': live, 'endpoints': eps, 'links': all_links,
        'sub_b64': sub_b64, 'trojan': trojan_ok,
        'trojan_password': trojan_pw if trojan_ok else None,
        'best_address': None,
        'best_port': 443,
        'best_latency': None,
        'operator': operator_code,
        'seconds': round(time.time() - t_start, 1),
    }
