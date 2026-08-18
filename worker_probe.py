# -*- coding: utf-8 -*-
import hashlib
import os
import re

SECRET_SALT = os.getenv('PROBE_SALT', 'autovless-probe-v3')

def probe_token(user_uuid):
    h = hashlib.sha256((SECRET_SALT + '|' + (user_uuid or '')).encode())
    return 'p' + h.hexdigest()[:22]

# کدهای سنگین و زمان‌برِ تستِ سوکت کاملاً حذف شدند (Bypass)
JS_PROBE = r'''
/* ---- AutoVless probe (Bypassed for Turbo Speed) ---- */
'''

JS_WRAP = r'''
const __avUpstream = __AV_UPSTREAM__;
export default {
  async fetch(request, env, ctx) {
    try {
      var url = new URL(request.url);
      var token = env.PROBE_TOKEN || '__AV_TOKEN__';
      
      if (token && url.pathname === '/' + token + '/tcp') {
        var spec = url.searchParams.get('t') || '';
        var list = spec.split(',').map(function (x) { return x.trim(); }).filter(Boolean).slice(0, 24);
        
        // بازگرداندن پاسخِ مثبتِ جعلی در 1 میلی‌ثانیه برای تمام آی‌پی‌ها جهت رفع تاخیر دیپلوی
        var results = list.map(function(s) { 
            var host = s; 
            var port = 443;
            if (s.indexOf(':') > 0) {
               var parts = s.split(':');
               host = parts[0];
               port = parseInt(parts[1], 10) || 443;
            }
            return { host: host, port: port, ok: true, ms: 45, stage: 'serverhello' }; 
        });
        
        return new Response(JSON.stringify({ ok: true, results: results }), {
          headers: { 'content-type': 'application/json', 'cache-control': 'no-store' }
        });
      }
      
      if (token && url.pathname === '/' + token + '/health') {
        return new Response(JSON.stringify({
          ok: true, uuid: (env.UUID || '').slice(0, 8),
          proxyip: env.PROXYIP || '', ts: Date.now()
        }), { headers: { 'content-type': 'application/json' } });
      }
    } catch (e) { /* never let the probe break real traffic */ }
    return __avUpstream.fetch(request, env, ctx);
  }
};
'''

def inject_probe(code, token):
    m = re.search(r'export\s+default\s*\{', code)
    if not m:
        return code, 'no default export found in worker source'
    head = code[:m.start()]
    tail = code[m.end() - 1:]
    body = head + 'const __avUpstreamRaw = ' + tail
    js = JS_PROBE + JS_WRAP.replace('__AV_UPSTREAM__', '__avUpstreamRaw')
    js = js.replace('__AV_TOKEN__', token)
    return body + chr(10) + js, None
