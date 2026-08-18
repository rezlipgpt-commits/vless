# -*- coding: utf-8 -*-
"""AutoVless v3 | All user-facing copy (fa/en), Telegram HTML flavour."""
from config import (BRAND, BTC_ADDR, ETH_ADDR, SIGNATURE, SUPPORT_ID,
                    TARGET_PING_MS, USDT_TRC20)

LINE = '\u2501' * 16
SIG = '\n\n<i>' + SIGNATURE + '</i>'


def sign(text):
    return text.rstrip() + SIG


# ---------------------------------------------------------------- buttons
BTN = {
    'fa': {
        'build': '\U0001F680  \u0633\u0627\u062e\u062a \u067e\u0646\u0644 \u062a\u0648\u0631\u0628\u0648',
        'manage': '\U0001F39B  \u0645\u062f\u06cc\u0631\u06cc\u062a \u067e\u0646\u0644 \u0645\u0646',
        'guide': '\U0001F4D6  \u0631\u0627\u0647\u0646\u0645\u0627\u06cc \u0627\u062a\u0635\u0627\u0644',
        'apps': '\U0001F4F1  \u0628\u0631\u0646\u0627\u0645\u0647\u200c\u0647\u0627 \u0648 \u0644\u06cc\u0646\u06a9 \u062f\u0627\u0646\u0644\u0648\u062f',
        'operator': '\U0001F4F6  \u0627\u067e\u0631\u0627\u062a\u0648\u0631 \u0645\u0646',
        'status': '\U0001F4CA  \u0648\u0636\u0639\u06cc\u062a \u0632\u0646\u062f\u0647 \u0634\u0628\u06a9\u0647',
        'support': '\U0001F4AC  \u067e\u0634\u062a\u06cc\u0628\u0627\u0646\u06cc',
        'donate': '\u2764\uFE0F  \u062d\u0645\u0627\u06cc\u062a \u0627\u0632 \u0645\u0627',
        'lang': '\U0001F310  English',
        'back': '\u2B05\uFE0F  \u0628\u0627\u0632\u06af\u0634\u062a',
        'rebuild': '\U0001F504  \u0628\u0627\u0632\u0633\u0627\u0632\u06cc \u067e\u0646\u0644',
        'rescan': '\u26A1\uFE0F  \u0627\u0633\u06a9\u0646 \u0645\u062c\u062f\u062f \u0622\u06cc\u200c\u067e\u06cc \u062a\u0645\u06cc\u0632',
        'sub': '\U0001F517  \u0644\u06cc\u0646\u06a9 \u0627\u0634\u062a\u0631\u0627\u06a9',
        'configs': '\U0001F4DD  \u06a9\u0627\u0646\u0641\u06cc\u06af\u200c\u0647\u0627\u06cc \u062a\u06a9\u06cc',
        'qr': '\U0001F4F7  \u0628\u0627\u0631\u06a9\u062f QR',
        'ping': '\U0001F4E1  \u062a\u0633\u062a \u067e\u06cc\u0646\u06af \u0632\u0646\u062f\u0647',
        'clash': '\U0001F9E9  \u062e\u0631\u0648\u062c\u06cc Clash',
        'delete': '\U0001F5D1  \u062d\u0630\u0641 \u067e\u0646\u0644',
        'token': '\U0001F511  \u062f\u0631\u06cc\u0627\u0641\u062a \u062a\u0648\u06a9\u0646 \u06a9\u0644\u0648\u062f\u0641\u0644\u0631',
        'join': '\U0001F4E3  \u0639\u0636\u0648\u06cc\u062a \u062f\u0631 \u06a9\u0627\u0646\u0627\u0644',
        'joined': '\u2705  \u0639\u0636\u0648 \u0634\u062f\u0645',
        'cdn': '\U0001F310  \u062f\u0627\u0645\u0646\u0647 \u0627\u062e\u062a\u0635\u0627\u0635\u06cc \u0645\u0646 (\u062a\u0648\u0635\u06cc\u0647)',
        'wdev': '\u26A1\uFE0F  workers.dev \u0631\u0627\u06cc\u06af\u0627\u0646',
        'yes': '\u2705  \u0628\u0644\u0647\u060c \u062d\u0630\u0641 \u06a9\u0646',
        'no': '\u274C  \u0627\u0646\u0635\u0631\u0627\u0641',
    },
    'en': {
        'build': '\U0001F680  Build Turbo Panel',
        'manage': '\U0001F39B  My Panel',
        'guide': '\U0001F4D6  Connection Guide',
        'apps': '\U0001F4F1  Apps & Downloads',
        'operator': '\U0001F4F6  My Operator',
        'status': '\U0001F4CA  Live Network Status',
        'support': '\U0001F4AC  Support',
        'donate': '\u2764\uFE0F  Support Us',
        'lang': '\U0001F310  \u0641\u0627\u0631\u0633\u06cc',
        'back': '\u2B05\uFE0F  Back',
        'rebuild': '\U0001F504  Rebuild Panel',
        'rescan': '\u26A1\uFE0F  Rescan Clean IP',
        'sub': '\U0001F517  Subscription Link',
        'configs': '\U0001F4DD  Single Configs',
        'qr': '\U0001F4F7  QR Code',
        'ping': '\U0001F4E1  Live Ping Test',
        'clash': '\U0001F9E9  Clash Export',
        'delete': '\U0001F5D1  Delete Panel',
        'token': '\U0001F511  Get Cloudflare Token',
        'join': '\U0001F4E3  Join Channel',
        'joined': '\u2705  I Joined',
        'cdn': '\U0001F310  My own domain (recommended)',
        'wdev': '\u26A1\uFE0F  Free workers.dev',
        'yes': '\u2705  Yes, delete',
        'no': '\u274C  Cancel',
    },
}


def welcome(lang, name, st):
    if lang == 'fa':
        return sign(
            '\u26A1\uFE0F <b>' + BRAND + '  \u0646\u0633\u062e\u0647 \u062a\u0648\u0631\u0628\u0648 \u06f3</b> \u26A1\uFE0F\n'
            + LINE + '\n'
            '\U0001F44B \u0633\u0644\u0627\u0645 <b>' + name + '</b> \u062c\u0627\u0646!\n'
            '\u0645\u0646 \u0631\u0648\u06cc \u0627\u06a9\u0627\u0646\u062a \u062e\u0648\u062f\u062a \u06cc\u06a9 \u067e\u0646\u0644 \u0627\u062e\u062a\u0635\u0627\u0635\u06cc \u0645\u06cc\u200c\u0633\u0627\u0632\u0645 \u0648 '
            '\u0633\u0631\u06cc\u0639\u200c\u062a\u0631\u06cc\u0646 \u0622\u06cc\u200c\u067e\u06cc\u200c\u0647\u0627\u06cc \u062a\u0645\u06cc\u0632 \u0631\u0627 \u062e\u0648\u062f\u06a9\u0627\u0631 \u0633\u0648\u0627\u0631 \u06a9\u0627\u0646\u0641\u06cc\u06af\u200c\u0647\u0627\u062a \u0645\u06cc\u200c\u06a9\u0646\u0645.\n\n'
            '\U0001F525 <b>\u0645\u0648\u062a\u0648\u0631 \u0632\u0646\u062f\u0647 \u0627\u06cc\u0646 \u0644\u062d\u0637\u0647</b>\n'
            '\u251C \U0001F4E1 \u0622\u06cc\u200c\u067e\u06cc \u062a\u0645\u06cc\u0632 \u0622\u0645\u0627\u062f\u0647: <b>' + str(st['cache']['alive']) + '</b>\n'
            '\u251C \U0001F680 \u0632\u06cc\u0631 ' + str(TARGET_PING_MS) + '\u0645\u06cc\u0644\u06cc\u200c\u0644\u0627\u0646\u06cc\u0647: <b>' + str(st['cache']['fast']) + '</b>\n'
            '\u251C \U0001F3C6 \u0628\u0647\u062a\u0631\u06cc\u0646 \u067e\u06cc\u0646\u06af: <b>' + str(st['cache']['best_ms']) + ' ms</b>\n'
            '\u2514 \U0001F6E1\uFE0F \u0631\u0644\u0647\u200c\u0647\u0627\u06cc \u0633\u0627\u0644\u0645: <b>' + str(st['pool']['healthy']) + '</b>\n\n'
            '\U0001F447 \u0627\u0632 \u062f\u06a9\u0645\u0647\u200c\u0647\u0627\u06cc \u067e\u0627\u06cc\u06cc\u0646 \u0634\u0631\u0648\u0639 \u06a9\u0646:')
    return sign(
        '\u26A1\uFE0F <b>' + BRAND + '  Turbo v3</b> \u26A1\uFE0F\n' + LINE + '\n'
        '\U0001F44B Hey <b>' + name + '</b>!\n'
        'I deploy a private panel on your own Cloudflare account and auto-mount '
        'the fastest clean IPs on your configs.\n\n'
        '\U0001F525 <b>Live engine</b>\n'
        '\u251C \U0001F4E1 Clean IPs ready: <b>' + str(st['cache']['alive']) + '</b>\n'
        '\u251C \U0001F680 Under ' + str(TARGET_PING_MS) + 'ms: <b>' + str(st['cache']['fast']) + '</b>\n'
        '\u251C \U0001F3C6 Best ping: <b>' + str(st['cache']['best_ms']) + ' ms</b>\n'
        '\u2514 \U0001F6E1\uFE0F Healthy relays: <b>' + str(st['pool']['healthy']) + '</b>\n\n'
        '\U0001F447 Pick an option:')


FORCE_JOIN = {
    'fa': sign('\u26D4\uFE0F <b>\u062f\u0633\u062a\u0631\u0633\u06cc \u0645\u062d\u062f\u0648\u062f \u0627\u0633\u062a</b>\n' + LINE +
               '\n\u0628\u0631\u0627\u06cc \u0627\u0633\u062a\u0641\u0627\u062f\u0647 \u0627\u0632 \u0631\u0628\u0627\u062a\u060c \u0627\u0648\u0644 \u062f\u0631 \u06a9\u0627\u0646\u0627\u0644 \u0645\u0627 \u0639\u0636\u0648 \u0634\u0648 \u067e\u0633 \u062f\u06a9\u0645\u0647\u200c\u06cc \u062a\u0627\u06cc\u06cc\u062f \u0631\u0627 \u0628\u0632\u0646. \U0001F49B'),
    'en': sign('\u26D4\uFE0F <b>Access restricted</b>\n' + LINE +
               '\nJoin our channel first, then tap the confirm button. \U0001F49B'),
}

TOKEN_ASK = {
    'fa': sign(
        '\U0001F680 <b>\u0633\u0627\u062e\u062a \u067e\u0646\u0644 \u062a\u0648\u0631\u0628\u0648</b>\n' + LINE + '\n'
        '<b>\u06f1\uFE0F\u20E3</b> \u062f\u06a9\u0645\u0647\u200c\u06cc \u0632\u06cc\u0631 \u0631\u0627 \u0628\u0632\u0646 (\u062f\u0633\u062a\u0631\u0633\u06cc\u200c\u0647\u0627 \u0627\u0632 \u0642\u0628\u0644 \u0627\u0646\u062a\u062e\u0627\u0628 \u0634\u062f\u0647).\n'
        '<b>\u06f2\uFE0F\u20E3</b> \u062f\u0631 \u06a9\u0644\u0648\u062f\u0641\u0644\u0631 <code>Continue to summary</code> \u0648 \u0628\u0639\u062f <code>Create Token</code>.\n'
        '<b>\u06f3\uFE0F\u20E3</b> \u062a\u0648\u06a9\u0646 \u0631\u0627 \u06a9\u067e\u06cc \u06a9\u0646 \u0648 \u0647\u0645\u06cc\u0646\u062c\u0627 \u0628\u0641\u0631\u0633\u062a.\n\n'
        '\U0001F512 \u062a\u0648\u06a9\u0646 \u0641\u0642\u0637 \u0631\u0648\u06cc \u0627\u06a9\u0627\u0646\u062a \u062e\u0648\u062f\u062a \u06a9\u0627\u0631 \u0645\u06cc\u200c\u06a9\u0646\u062f \u0648 \u0641\u0642\u0637 \u0628\u0631\u0627\u06cc \u0633\u0627\u062e\u062a \u0648\u0631\u06a9\u0631 \u0644\u0627\u0632\u0645 \u0627\u0633\u062a.\n'
        '\u23F1 \u0645\u06cc\u0627\u0646\u06af\u06cc\u0646 \u0632\u0645\u0627\u0646 \u062a\u062d\u0648\u06cc\u0644: <b>\u06f2\u06f0 \u062a\u0627 \u06f4\u06f5 \u062b\u0627\u0646\u06cc\u0647</b> \u26A1\uFE0F'),
    'en': sign(
        '\U0001F680 <b>Build your Turbo panel</b>\n' + LINE + '\n'
        '<b>1\uFE0F\u20E3</b> Tap the button below (permissions pre-selected).\n'
        '<b>2\uFE0F\u20E3</b> In Cloudflare press <code>Continue to summary</code> then '
        '<code>Create Token</code>.\n'
        '<b>3\uFE0F\u20E3</b> Copy the token and paste it here.\n\n'
        '\U0001F512 The token only touches your own account.\n'
        '\u23F1 Average delivery time: <b>20-45 seconds</b> \u26A1\uFE0F'),
}

PROGRESS = {
    'relay': {'fa': '\U0001F6E1\uFE0F \u0627\u0646\u062a\u062e\u0627\u0628 \u0631\u0644\u0647\u200c\u06cc \u0633\u0627\u0644\u0645 \u0627\u0632 \u0627\u0633\u062a\u062e\u0631 \u06af\u0631\u0645 ...',
              'en': '\U0001F6E1\uFE0F Picking a healthy relay from the warm pool ...'},
    'engine': {'fa': '\u2699\uFE0F \u0622\u0645\u0627\u062f\u0647\u200c\u0633\u0627\u0632\u06cc \u0645\u0648\u062a\u0648\u0631 \u0648\u0631\u06a9\u0631 ...',
               'en': '\u2699\uFE0F Preparing the worker engine ...'},
    'upload': {'fa': '\u26A1\uFE0F \u0622\u067e\u0644\u0648\u062f \u0631\u0648\u06cc \u06a9\u0644\u0648\u062f\u0641\u0644\u0631 ...',
               'en': '\u26A1\uFE0F Uploading to Cloudflare ...'},
    'warmup': {'fa': '\u23F3 \u0641\u0639\u0627\u0644 \u0634\u062f\u0646 \u062f\u0627\u0645\u0646\u0647 \u0648 \u06af\u0648\u0627\u0647\u06cc ...',
               'en': '\u23F3 Waiting for hostname + certificate ...'},
    'scan': {'fa': '\U0001F4E1 \u062a\u0627\u06cc\u06cc\u062f \u0633\u0631\u06cc\u0639\u200c\u062a\u0631\u06cc\u0646 \u0622\u06cc\u200c\u067e\u06cc\u200c\u0647\u0627 \u0631\u0648\u06cc \u067e\u0646\u0644 \u062a\u0648 ...',
             'en': '\U0001F4E1 Verifying the fastest IPs against your panel ...'},
}


def progress_block(lang, done_keys, current):
    rows = []
    order = ['relay', 'engine', 'upload', 'warmup', 'scan']
    for k in order:
        label = PROGRESS[k][lang]
        if k in done_keys:
            rows.append('\u2705 ' + label.replace(' ...', ''))
        elif k == current:
            rows.append('\U0001F504 <b>' + label + '</b>')
        else:
            rows.append('\u25AB\uFE0F <i>' + label.replace(' ...', '') + '</i>')
    head = ('\u26A1\uFE0F <b>\u062f\u0631 \u062d\u0627\u0644 \u0633\u0627\u062e\u062a \u067e\u0646\u0644 \u062a\u0648\u0631\u0628\u0648</b>\n'
            if lang == 'fa' else '\u26A1\uFE0F <b>Building your Turbo panel</b>\n')
    return sign(head + LINE + '\n' + '\n'.join(rows))


def success(lang, res, op_label):
    eps = res.get('endpoints') or []
    fast = [e for e in eps if (e.get('total_ms') or 999) <= TARGET_PING_MS]
    best = res.get('best_latency')
    protos = 'VLESS + TROJAN' if res.get('trojan') else 'VLESS'
    warn = ''
    if not res.get('live'):
        warn = ('\n\n\u26A0\uFE0F <i>\u0648\u0631\u06a9\u0631 \u062f\u06cc\u067e\u0644\u0648\u06cc \u0634\u062f \u0648\u0644\u06cc \u0647\u0646\u0648\u0632 \u06af\u0648\u0627\u0647\u06cc \u0644\u0628\u0647 \u0641\u0639\u0627\u0644 \u0646\u0634\u062f\u0647. \u06f2 \u062f\u0642\u06cc\u0642\u0647 \u062f\u06cc\u06af\u0631 \u0631\u0648\u06cc \u0627\u0633\u06a9\u0646 \u0645\u062c\u062f\u062f \u0628\u0632\u0646.</i>'
                if lang == 'fa' else
                '\n\n\u26A0\uFE0F <i>Worker deployed but the edge certificate is not live yet. '
                'Hit Rescan in ~2 minutes.</i>')
    if lang == 'fa':
        return sign(
            '\U0001F389 <b>\u067e\u0646\u0644 \u062a\u0648 \u0622\u0645\u0627\u062f\u0647 \u0634\u062f!</b> \U0001F680\n' + LINE + '\n'
            '\u251C \u23F1 \u0632\u0645\u0627\u0646 \u0633\u0627\u062e\u062a: <b>' + str(res.get('seconds')) + ' \u062b\u0627\u0646\u06cc\u0647</b>\n'
            '\u251C \U0001F3C6 \u0628\u0647\u062a\u0631\u06cc\u0646 \u067e\u06cc\u0646\u06af: <b>' + str(best or '-') + ' ms</b>\n'
            '\u251C \U0001F680 \u0632\u06cc\u0631 ' + str(TARGET_PING_MS) + 'ms: <b>' + str(len(fast)) + '</b> \u0627\u0646\u062f\u067e\u0648\u06cc\u0646\u062a\n'
            '\u251C \U0001F4E6 \u062a\u0639\u062f\u0627\u062f \u06a9\u0627\u0646\u0641\u06cc\u06af: <b>' + str(len(res.get('links') or [])) + '</b>\n'
            '\u251C \U0001F9EA \u067e\u0631\u0648\u062a\u06a9\u0644\u200c\u0647\u0627: <b>' + protos + '</b>\n'
            '\u251C \U0001F4F6 \u0627\u067e\u0631\u0627\u062a\u0648\u0631: <b>' + op_label + '</b>\n'
            '\u2514 \U0001F310 \u0645\u06cc\u0632\u0628\u0627\u0646: <code>' + res['host'] + '</code>\n\n'
            '\U0001F4A1 <b>\u062f\u0631 \u06a9\u0644\u0627\u06cc\u0646\u062a Real Delay \u0628\u06af\u06cc\u0631 \u0648 \u0633\u0631\u06cc\u0639\u200c\u062a\u0631\u06cc\u0646 \u0631\u0627 \u0627\u0646\u062a\u062e\u0627\u0628 \u06a9\u0646.</b>\n'
            '\U0001F525 <b>Fragment \u0631\u0627 \u0631\u0648\u0634\u0646 \u06a9\u0646</b> \u0627\u06cc\u0646 \u06cc\u06a9 \u062a\u0646\u0637\u06cc\u0645 \u0627\u0632 \u0647\u0631 \u0622\u06cc\u200c\u067e\u06cc \u062a\u0645\u06cc\u0632\u06cc \u0645\u0648\u0642\u0631\u062a\u0631 \u0627\u0633\u062a.' + warn)
    return sign(
        '\U0001F389 <b>Your panel is live!</b> \U0001F680\n' + LINE + '\n'
        '\u251C \u23F1 Build time: <b>' + str(res.get('seconds')) + 's</b>\n'
        '\u251C \U0001F3C6 Best ping: <b>' + str(best or '-') + ' ms</b>\n'
        '\u251C \U0001F680 Under ' + str(TARGET_PING_MS) + 'ms: <b>' + str(len(fast)) + '</b> endpoints\n'
        '\u251C \U0001F4E6 Configs: <b>' + str(len(res.get('links') or [])) + '</b>\n'
        '\u251C \U0001F9EA Protocols: <b>' + protos + '</b>\n'
        '\u251C \U0001F4F6 Operator: <b>' + op_label + '</b>\n'
        '\u2514 \U0001F310 Host: <code>' + res['host'] + '</code>\n\n'
        '\U0001F4A1 <b>Run Real Delay in your client and pick the fastest.</b>\n'
        '\U0001F525 <b>Enable Fragment</b>, it beats any clean IP on Iranian ISPs.' + warn)


def panel_home(lang, row, st):
    ping = row.get('best_latency')
    if lang == 'fa':
        return sign(
            '\U0001F39B <b>\u067e\u0646\u0644 \u0645\u062f\u06cc\u0631\u06cc\u062a \u0645\u0646</b>\n' + LINE + '\n'
            '\u251C \U0001F7E2 \u0648\u0636\u0639\u06cc\u062a: <b>\u0641\u0639\u0627\u0644</b>\n'
            '\u251C \U0001F310 \u0645\u06cc\u0632\u0628\u0627\u0646: <code>' + str(row.get('worker_host')) + '</code>\n'
            '\u251C \U0001F3C6 \u0628\u0647\u062a\u0631\u06cc\u0646 \u067e\u06cc\u0646\u06af: <b>' + str(ping or '-') + ' ms</b>\n'
            '\u251C \U0001F4E1 \u0622\u062f\u0631\u0633 \u0641\u0639\u0644\u06cc: <code>' + str(row.get('best_address') or '-') + '</code>\n'
            '\u251C \U0001F6E1\uFE0F \u0631\u0644\u0647: <code>' + str((row.get('proxyip') or '-').split(',')[0]) + '</code>\n'
            '\u2514 \U0001F504 \u062a\u0631\u0645\u06cc\u0645 \u062e\u0648\u062f\u06a9\u0627\u0631: <b>\u0631\u0648\u0634\u0646</b>\n\n'
            '\u26A1\uFE0F \u0627\u0633\u062a\u062e\u0631 \u0632\u0646\u062f\u0647: <b>' + str(st['cache']['fast']) + '</b> \u0622\u06cc\u200c\u067e\u06cc \u0632\u06cc\u0631 ' + str(TARGET_PING_MS) + 'ms')
    return sign(
        '\U0001F39B <b>My Panel</b>\n' + LINE + '\n'
        '\u251C \U0001F7E2 Status: <b>Active</b>\n'
        '\u251C \U0001F310 Host: <code>' + str(row.get('worker_host')) + '</code>\n'
        '\u251C \U0001F3C6 Best ping: <b>' + str(ping or '-') + ' ms</b>\n'
        '\u251C \U0001F4E1 Current address: <code>' + str(row.get('best_address') or '-') + '</code>\n'
        '\u251C \U0001F6E1\uFE0F Relay: <code>' + str((row.get('proxyip') or '-').split(',')[0]) + '</code>\n'
        '\u2514 \U0001F504 Auto-heal: <b>ON</b>\n\n'
        '\u26A1\uFE0F Live pool: <b>' + str(st['cache']['fast']) + '</b> IPs under ' + str(TARGET_PING_MS) + 'ms')
