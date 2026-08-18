# -*- coding: utf-8 -*-
"""AutoVless v3 | Entry point for Ubuntu VPS.

  python3 main.py            -> ربات + وب‌سرور + همه‌ی دیمن‌ها
  python3 main.py --scan     -> فقط یک دور اسکن و گزارش (برای تست سرعت)
  python3 main.py --doctor   -> بررسی سلامت نصب و تنظیمات
"""
import json
import sys
import threading
import time


def banner():
    print('=' * 58)
    print('  AutoVless v3  |  Turbo edition for Ubuntu VPS')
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
    print('[db] ready')

    # استخر گرم را همین ابتدا پر می‌کنیم تا اولین کاربر هم سریع سرویس بگیرد
    print('[cache] warming clean-IP pool ...')
    ipcache.start_daemon()
    print('[cache]', json.dumps(ipcache.stats(), ensure_ascii=False))

    print('[relay] warming ProxyIP pool ...')
    px.start_daemon()
    print('[relay]', json.dumps(px.stats(), ensure_ascii=False))

    autoheal.start_daemon()
    print('[autoheal] daemon started')

    if config.ENABLE_WEB:
        threading.Thread(target=web.run, daemon=True, name='web').start()
        print('[web] listening on %s:%s' % (config.WEB_HOST, config.WEB_PORT))

    print('[bot] starting ...')
    bot.app.run()
    return 0


if __name__ == '__main__':
    sys.exit(main() or 0)
