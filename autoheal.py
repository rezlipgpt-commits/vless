# -*- coding: utf-8 -*-
"""AutoVless v3 | Auto-heal daemon.

هر ورکر دیپلوی‌شده را می‌پاید و لحظه‌ای که رله‌اش می‌افتد، یک رله‌ی سالم
جایگزین می‌کند. کاربر هیچ کاری نمی‌کند، آدرس داخل لینک عوض نمی‌شود، پس
نیازی به ایمپورت مجدد نیست.
"""
import threading
import time

import cf_deploy as cfd
import db
import proxyip as px
import worker_probe as wpx
from config import AUTOHEAL_SEC

_state = {'at': 0, 'checked': 0, 'healed': 0, 'failed': 0}


def repair(api_token, account_id, worker_name, user_uuid, probe_tok, new_spec):
    code, _src, err = cfd.fetch_engine()
    if err or not code:
        return False, err or 'no engine'
    code, err = cfd.inject(code, user_uuid, new_spec, user_uuid)
    if err:
        return False, err
    if probe_tok:
        code, _ = wpx.inject_probe(code, probe_tok)
    return cfd.upload_worker(api_token, account_id, worker_name, code, user_uuid,
                             new_spec, probe_tok or '', user_uuid)


def check_one(row):
    host = row.get('worker_host')
    probe_tok = row.get('probe_token') or wpx.probe_token(row.get('user_uuid') or '')
    spec = row.get('proxyip') or ''
    px.register_probe(host, probe_tok)

    current = []
    for part in [p for p in spec.split(',') if p][:3]:
        h, _, p = part.partition(':')
        current.append({'host': h, 'port': int(p) if p.isdigit() else 443})
    verdict = px.verify_via_worker(host, probe_tok, current or None, timeout=20)
    if verdict.get('passed'):
        return 'ok'

    fresh = px.active_string()
    if not fresh or fresh == spec:
        px.cycle()
        fresh = px.active_string()
    if not fresh or fresh == spec:
        return 'no-candidate'

    ok, _err = repair(row['api_token'], row['account_id'], row['worker_name'],
                      row['user_uuid'], probe_tok, fresh)
    if ok:
        db.update(row['user_id'], proxyip=fresh)
        return 'healed'
    return 'failed'


def sweep():
    checked = healed = failed = 0
    for row in db.all_panels():
        try:
            r = check_one(row)
        except Exception:
            r = 'failed'
        checked += 1
        if r == 'healed':
            healed += 1
        elif r in ('failed', 'no-candidate'):
            failed += 1
        time.sleep(1)   # مراعات ریت‌لیمیت API کلودفلر
    _state.update(at=time.time(), checked=checked, healed=healed, failed=failed)
    return dict(_state)


def status():
    return dict(_state)


def _loop():
    time.sleep(90)      # اول استخر گرم شود
    while True:
        try:
            sweep()
        except Exception:
            pass
        time.sleep(AUTOHEAL_SEC)


def start_daemon():
    t = threading.Thread(target=_loop, daemon=True, name='autoheal')
    t.start()
    return t
