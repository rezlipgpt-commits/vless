# -*- coding: utf-8 -*-
"""AutoVless v3 | Subscription + health web server (Flask).

لینک اشتراک از خودِ VPS شما سرو می‌شود، نه از دامنه‌ی ورکر. اینطوری اگر
آی‌پی‌های کانفیگ عوض شوند، کاربر فقط در کلاینت Update می‌زند و لازم نیست
چیزی را دوباره ایمپورت کند.
"""
import base64
import json

from flask import Flask, Response, jsonify, request

import autoheal
import db
import ipcache
import links as lk
import proxyip as px
from config import BRAND, SIGNATURE, WEB_HOST, WEB_PORT

flask_app = Flask(__name__)


@flask_app.route('/')
def index():
    return Response('AutoVless v3 is running. ' + SIGNATURE, mimetype='text/plain')


@flask_app.route('/health')
def health():
    return jsonify({'ok': True, 'clean_ips': ipcache.stats(),
                    'relays': px.stats(), 'autoheal': autoheal.status(),
                    'stats': db.counters()})


@flask_app.route('/sub/<token>')
def sub(token):
    row = db.by_sub_token(token)
    if not row:
        return Response('not found', status=404)
    fmt = (request.args.get('format') or '').lower()
    try:
        items = json.loads(row.get('links_json') or '[]')
    except Exception:
        items = []
    if fmt in ('raw', 'text', 'plain'):
        return Response(chr(10).join(items), mimetype='text/plain')
    if fmt in ('clash', 'yaml', 'yml'):
        meta = [{'address': row.get('best_address') or row.get('worker_host'),
                 'port': row.get('best_port') or 443,
                 'uuid': row.get('user_uuid'), 'tls': True}]
        return Response(lk.clash_yaml(meta, row.get('worker_host')),
                        mimetype='text/yaml')
    payload = row.get('sub_b64') or base64.b64encode(
        chr(10).join(items).encode()).decode()
    resp = Response(payload, mimetype='text/plain')
    resp.headers['Profile-Title'] = BRAND
    resp.headers['Profile-Update-Interval'] = '6'
    resp.headers['Subscription-Userinfo'] = 'upload=0; download=0; total=0'
    return resp


def run():
    from waitress import serve
    serve(flask_app, host=WEB_HOST, port=WEB_PORT, threads=8, _quiet=True)
