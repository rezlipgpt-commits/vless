# -*- coding: utf-8 -*-
"""AutoVless v4 | Entry point for Ubuntu VPS.

  python3 main.py            -> ربات + وب‌سرور + همه‌ی دیمن‌ها
  python3 main.py --scan     -> فقط یک دور اسکن و گزارش
  python3 main.py --doctor   -> بررسی سلامت نصب و تنظیمات
"""
import json
import sys
import threading
import time

# مهم: باید قبل از import config اجرا شود، چون config مقادیر env را هنگام import می‌خواند.
try:
    import env_loader
    env_loader.load()
except Exception:
    pass

try:
    import uvloop  # type: ignore
    uvloop.install()
except Exception:
    pass


def banner():
    print('=' * 58)
    print('  AutoVless v4  |  Turbo edition for Ubuntu VPS')
    print('  By ARjey(tm)')
    print('=' * 58)


def doctor():
    import config
    import ipcache
    import netutils as nu
    import proxyip as px
    banner()
    miss = config.missing()
    print('[env] missing:', miss or 'none')
    print('[db ] path:', config.DB_PATH)
    print('[net] resolving a clean domain ...')
    print('      ', nu.resolve_domain('icook.hk'))
    print('[net] trace probe on 104.16.0.1 ...')
    print('      ', nu.trace_probe('104.16.0.1'))
    ipcache.init()
    px.init()
    print('[cache]', ipcache.stats())
    print('[relay]', px.stats())
    if miss:
        print('\n!! set the missing variables in .env then run again')
        return 1
    print('\nall good. run:  python3 main.py')
    return 0


def scan_once():
    import ipcache
    import proxyip as px
    banner()
    t0 = time.time()
    print('[1/2] clean-ip cycle ...')
    print('     ', json.dumps(ipcache.cycle(), ensure_ascii=False))
    print('[2/2] relay cycle ...')
    px.init()
    print('     ', json.dumps(px.cycle(), ensure_ascii=False, default=str))
    print('cache:', json.dumps(ipcache.stats(), ensure_ascii=False))
    print('relays:', json.dumps(px.stats(), ensure_ascii=False))
    print('total %.1fs' % (time.time() - t0))
    return 0


def _background_warmups():
    """گرم‌سازی‌هایی که قبلا استارت ربات را چندین ثانیه عقب می‌انداختند."""
    try:
        import cf_deploy
        cf_deploy.prewarm()
    except Exception:
        pass


def main():
    import config
    if '--doctor' in sys.argv:
        return doctor()
    if '--scan' in sys.argv:
        return scan_once()

    miss = config.missing()
    if miss:
        print('Missing required env vars: ' + ', '.join(miss))
        print('Copy .env.example to .env and fill them in.')
        return 2

    banner()
    import autoheal
    import bot
    import db
    import ipcache
    import proxyip as px
    import web

    db.init()
    ipcache.init()
    px.init()
    print('[db] ready')

    print('[cache] starting clean-IP daemon ...')
    ipcache.start_daemon()
    print('[cache]', json.dumps(ipcache.stats(), ensure_ascii=False))

    print('[relay] starting ProxyIP daemon ...')
    px.start_daemon(boot_blocking=False)
    print('[relay]', json.dumps(px.stats(), ensure_ascii=False))

    autoheal.start_daemon()
    print('[autoheal] daemon started')

    threading.Thread(target=_background_warmups, daemon=True, name='prewarm').start()

    if config.ENABLE_WEB:
        threading.Thread(target=web.run, daemon=True, name='web').start()
        print('[web] listening on %s:%s' % (config.WEB_HOST, config.WEB_PORT))

    print('[bot] starting ...')
    bot.app.run()
    return 0


if __name__ == '__main__':
    sys.exit(main() or 0)
