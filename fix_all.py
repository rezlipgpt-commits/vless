# -*- coding: utf-8 -*-
import py_compile
import os
import re

# ۱. اصلاح کامل و تمیز فایل links.py
links_path = '/opt/autovless/links.py'
with open(links_path, 'r', encoding='utf-8') as f:
    l_code = f.read()

# پاکسازی کدهای قبلی مبدل
for fn in ['parse_link', 'build_clash_yaml', 'build_singbox_json', 'build_xray_json', 'build_sub_b64']:
    l_code = re.sub(r'def ' + fn + r'\(.*', '', l_code, flags=re.DOTALL)

l_addons = """
import urllib.parse
import json
import base64

def parse_link(link):
    try:
        link = link.strip()
        if not (link.startswith('vless://') or link.startswith('trojan://')):
            return None
        proto, rest = link.split('://', 1)
        main_part, tag = rest.split('#', 1) if '#' in rest else (rest, 'Config')
        tag = urllib.parse.unquote(tag)
        
        auth_host_port, query_str = main_part.split('?', 1) if '?' in main_part else (main_part, '')
        uuid_pwd, host_port = auth_host_port.split('@', 1) if '@' in auth_host_port else ('', auth_host_port)
        if ':' in host_port:
            server, port = host_port.split(':', 1)
        else:
            server, port = host_port, '443'
            
        query = dict(urllib.parse.parse_qsl(query_str))
        tls = query.get('security') == 'tls' or query.get('tls') == '1' or query.get('type') == 'tls'
        
        return {
            'proto': proto, 'tag': tag, 'server': server, 'port': int(port) if port.isdigit() else 443,
            'auth': uuid_pwd, 'tls': tls, 'sni': query.get('sni', server),
            'path': query.get('path', '/'), 'host': query.get('host', server)
        }
    except Exception:
        return None

def build_clash_yaml(links):
    lines = [
        "mode: rule", "ipv6: false", "allow-lan: false",
        "dns:", "  enable: true", "  enhanced-mode: fake-ip",
        "  nameserver: [1.1.1.1, 8.8.8.8]", "proxies:"
    ]
    names = []
    for link in links:
        p = parse_link(link)
        if not p: continue
        names.append(p['tag'])
        lines.append(f"  - name: '{p['tag']}'")
        lines.append(f"    type: {p['proto']}")
        lines.append(f"    server: {p['server']}")
        lines.append(f"    port: {p['port']}")
        if p['proto'] == 'vless':
            lines.append(f"    uuid: {p['auth']}")
        else:
            lines.append(f"    password: {p['auth']}")
        lines.append("    udp: true")
        lines.append(f"    tls: {'true' if p['tls'] else 'false'}")
        if p['tls']:
            lines.append("    skip-cert-verify: true")
            lines.append(f"    servername: {p['sni']}")
        lines.append("    network: ws")
        lines.append("    ws-opts:")
        lines.append(f"      path: \\"{p['path']}\\"")
        lines.append("      headers:")
        lines.append(f"        Host: {p['host']}")
        
    lines.append("proxy-groups:")
    lines.append("  - name: 🚀 AutoVless Smart")
    lines.append("    type: url-test")
    lines.append("    url: http://cp.cloudflare.com/generate_204")
    lines.append("    interval: 300")
    lines.append("    proxies:")
    for n in names: lines.append(f"      - '{n}'")
    lines.append("rules:")
    lines.append("  - DOMAIN-SUFFIX,ir,DIRECT")
    lines.append("  - GEOIP,IR,DIRECT")
    lines.append("  - MATCH,🚀 AutoVless Smart")
    return "\\n".join(lines)

def build_singbox_json(links):
    outbounds = [
        {"type": "direct", "tag": "direct"},
        {"type": "block", "tag": "block"},
        {"type": "selector", "tag": "🚀 AutoVless Smart", "outbounds": []}
    ]
    names = []
    for link in links:
        p = parse_link(link)
        if not p: continue
        names.append(p['tag'])
        out = {
            "type": p['proto'],
            "tag": p['tag'],
            "server": p['server'],
            "server_port": p['port'],
            "transport": {
                "type": "ws", "path": p['path'], "headers": {"Host": p['host']}
            }
        }
        if p['proto'] == 'vless':
            out["uuid"] = p['auth']
        else:
            out["password"] = p['auth']
        if p['tls']:
            out["tls"] = {"enabled": True, "server_name": p['sni'], "insecure": True}
        outbounds.append(out)
        
    outbounds[2]["outbounds"] = names
    route = {"rules": [{"domain_suffix": [".ir"], "geoip": ["ir"], "outbound": "direct"}], "auto_detect_interface": True}
    return json.dumps({"outbounds": outbounds, "route": route}, indent=2)

def build_xray_json(links):
    outbounds = [{"protocol": "freedom", "tag": "direct"}, {"protocol": "blackhole", "tag": "block"}]
    for link in links:
        p = parse_link(link)
        if not p: continue
        out = {
            "tag": p['tag'],
            "protocol": p['proto'],
            "settings": {
                "vnext": [{"address": p['server'], "port": p['port'], "users": [{"id": p['auth'], "encryption": "none"}]}] if p['proto']=='vless' else {"servers": [{"address": p['server'], "port": p['port'], "password": p['auth']}]}
            },
            "streamSettings": {
                "network": "ws",
                "security": "tls" if p['tls'] else "none",
                "wsSettings": {"path": p['path'], "headers": {"Host": p['host']}}
            }
        }
        if p['tls']: out["streamSettings"]["tlsSettings"] = {"serverName": p['sni'], "allowInsecure": True}
        outbounds.append(out)
    
    routing = {"domainStrategy": "AsIs", "rules": [{"type": "field", "outboundTag": "direct", "domain": ["ext:geosite.dat:ir", "domain:ir"]}]}
    return json.dumps({"outbounds": outbounds, "routing": routing}, indent=2)

def build_sub_b64(links):
    joined = "\\n".join(links)
    return base64.b64encode(joined.encode('utf-8')).decode('utf-8')
"""

with open(links_path, 'w', encoding='utf-8') as f:
    f.write(l_code.strip() + '\n' + l_addons.strip() + '\n')

# ۲. اصلاح کامل bot.py
bot_path = '/opt/autovless/bot.py'
with open(bot_path, 'r', encoding='utf-8') as f:
    b_code = f.read()

# اصلاح تابع on_text برای دریافت صحیح کانفیگ
text_handler_pattern = r'@app\.on_message\(filters\.private & filters\.text\)\s+async def on_text\(client, message\):.*'
new_on_text = """@app.on_message(filters.private & filters.text)
async def on_text(client, message):
    uid = message.from_user.id
    stt = states.get(uid)
    lang = L(uid)
    
    # --- بخش تبدیل لینک ---
    if stt and stt.get('mode') == 'await_convert_link':
        text = message.text or ''
        import re
        vless_links = re.findall(r'(?:vless|trojan)://[^\s]+', text)
        if not vless_links:
            await message.reply_text(tx.sign('❌ هیچ لینک VLESS یا Trojan معتبری پیدا نشد. دوباره امتحان کن.' if lang == 'fa' else '❌ No links found.'), parse_mode=enums.ParseMode.HTML)
            return
        
        stt['links'] = vless_links
        kb = InlineKeyboardMarkup([
            [InlineKeyboardButton('🧩 Clash / Mihomo (.yaml)', callback_data='fmt_clash')],
            [InlineKeyboardButton('📦 Sing-box / Neko (.json)', callback_data='fmt_singbox')],
            [InlineKeyboardButton('⚙️ Xray-core / v2rayN (.json)', callback_data='fmt_xray')],
            [InlineKeyboardButton('🔗 فایل اشتراک خام (Base64)', callback_data='fmt_b64')],
            [InlineKeyboardButton(BTN[lang]['back'], callback_data='home')]
        ])
        
        await message.reply_text(
            tx.sign(f'✅ <b>{len(vless_links)} کانفیگ با موفقیت شناسایی شد!</b>\\n\\n👇 حالا فرمت دلخواهت را برای تبدیل انتخاب کن:' if lang == 'fa' else f'✅ <b>{len(vless_links)} configs found!</b> Select format:'),
            reply_markup=kb, parse_mode=enums.ParseMode.HTML
        )
        return

    # --- بخش پشتیبانی ---
    if stt and stt.get('mode') == 'await_support_msg':
        user_info = f"👤 کاربر: {message.from_user.first_name}\\nآیدی: <code>{uid}</code>\\nیوزرنیم: @{message.from_user.username or 'ندارد'}\\n\\n📝 متن پیام:\\n{message.text}"
        sent = False
        for adm in ADMINS:
            try:
                await client.send_message(adm, user_info)
                sent = True
            except Exception:
                pass
        states.pop(uid, None)
        if sent:
            text = '✅  پیام شما با موفقیت به مدیریت ارسال شد و در اسرع وقت بررسی می‌شود.' if lang == 'fa' else '✅  Your message was successfully sent to the admin.'
        else:
            text = '❌  خطایی در ارسال پیام رخ داد. لطفاً مطمئن شوید آیدی ادمین به درستی تنظیم شده است.' if lang == 'fa' else '❌  Error sending message. Please ensure admin ID is set correctly.'
        await message.reply_text(tx.sign(text), reply_markup=kb_main(lang, bool(db.panel_of(uid))), parse_mode=enums.ParseMode.HTML)
        return
        
    # --- بخش ساخت پنل (توکن) ---
    if not stt or stt.get('mode') != 'await_token':
        return
    token = (message.text or '').strip()
    if len(token) < 30 or ' ' in token:
        await message.reply_text(tx.sign(
            '❌  <b>توکن نامعتبر است.</b>\\nفقط رشته‌ی توکن را بفرست (بدون فاصله).'
            if lang == 'fa' else '❌  <b>Invalid token.</b>'),
            parse_mode=enums.ParseMode.HTML)
        return
    try:
        await message.delete()
    except Exception:
        pass
    m = await message.reply_text('🔎 ' + ('در حال بررسی توکن ...' if lang == 'fa'
                                         else 'Validating token ...'))
    account_id, err = await asyncio.to_thread(cfd.get_account_id, token)
    if err:
        await edit(m, tx.sign('❌  <b>توکن قبول نشد:</b> <code>' + str(err) + '</code>'
                              if lang == 'fa' else
                              '❌  <b>Token rejected:</b> <code>'
+ str(err) + '</code>'),
                   kb_back(lang))
        states.pop(uid, None)
        return
    zones = await asyncio.to_thread(cfd.get_zones, token)
    stt['token'] = token
    stt['account_id'] = account_id
    if zones:
        stt['zone'] = {'id': zones[0]['id'], 'name': zones[0]['name']}
        await edit(m, tx.sign(
            '🌐 <b>دامنه پیدا شد:</b> <code>' + zones[0]['name']
+ '</code>\\n' + tx.LINE
            + '\\nکانفیگ را پشت <b>دامنه‌ی خودت</b> بسازم یا روی '            '<code>workers.dev</code> رایگان؟\\n\\n'
            '💡 <b>شدیداً دامنه‌ی خودت را انتخاب کن</b>: دامنه‌های workers.dev روی SNI '
            'فیلتر می‌شوند و پایداری‌شان چند برابر کمتر است.'
            if lang == 'fa' else
            '🌐 <b>Domain found:</b> <code>' + zones[0]['name'] + '</code>\\n'
            'Use your own domain (CDN) or free workers.dev?\\n\\n'
            '💡 Strongly prefer your own domain.'), kb_cdn(lang))        return
    await start_build(client, m, uid, token, use_cdn=False)"""

b_code = re.sub(text_handler_pattern, new_on_text, b_code, flags=re.DOTALL)

with open(bot_path, 'w', encoding='utf-8') as f:
    f.write(b_code)

# تست سینتکس فایل‌ها
py_compile.compile(links_path)
py_compile.compile(bot_path)
print("✅ فایل‌ها بدون هیچ اروری کامپایل شدند!")
