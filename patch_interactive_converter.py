# -*- coding: utf-8 -*-
import os
import re

# ==========================================
# 1. Update links.py (اضافه کردن موتورهای Xray و Base64)
# ==========================================
links_path = '/opt/autovless/links.py'
with open(links_path, 'r', encoding='utf-8') as f:
    links_code = f.read()

new_engines = """
def build_xray_json(links):
    outbounds = [{"protocol": "freedom", "tag": "direct"}, {"protocol": "blackhole", "tag": "block"}]
    for link in links:
        p = parse_link(link)
        if not p: continue
        out = {
            "tag": p['tag'],
            "protocol": p['proto'],
            "settings": {
                "vnext": [{"address": p['server'], "port": p['port'], "users": [{"id": p['auth'], "encryption": "none"}]}]
            },
            "streamSettings": {
                "network": "ws",
                "security": "tls" if p['tls'] else "none",
                "wsSettings": {"path": p['path'], "headers": {"Host": p['host']}}
            }
        }
        if p['tls']: out["streamSettings"]["tlsSettings"] = {"serverName": p['sni'], "allowInsecure": True}
        outbounds.append(out)
    
    routing = {
        "domainStrategy": "AsIs",
        "rules": [{"type": "field", "outboundTag": "direct", "domain": ["ext:geosite.dat:ir", "domain:ir"]}]
    }
    return json.dumps({"outbounds": outbounds, "routing": routing}, indent=2)

import base64
def build_sub_b64(links):
    joined = chr(10).join(links)
    return base64.b64encode(joined.encode('utf-8')).decode('utf-8')
"""
if 'def build_xray_json' not in links_code:
    links_code += '\n' + new_engines.strip() + '\n'
    with open(links_path, 'w', encoding='utf-8') as f:
        f.write(links_code)

# ==========================================
# 2. Update bot.py (تغییر جریان دریافت متن و اضافه کردن دکمه‌های فرمت)
# ==========================================
bot_path = '/opt/autovless/bot.py'
with open(bot_path, 'r', encoding='utf-8') as f:
    bot_code = f.read()

# الف) جایگزین کردن بخش دریافت متن (text handler)
old_text_handler = re.search(r'# --- بخش تبدیل لینک ---.*?# --- بخش پشتیبانی ---', bot_code, re.DOTALL).group(0)

new_text_handler = """# --- بخش تبدیل لینک ---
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
            [InlineKeyboardButton('🔗 لینک اشتراک استاندارد (Base64)', callback_data='fmt_b64')],
            [InlineKeyboardButton(b['back'], callback_data='home')]
        ])
        
        await message.reply_text(
            tx.sign(f'✅ <b>{len(vless_links)} کانفیگ با موفقیت شناسایی شد!</b>\\n\\n👇 حالا فرمت دلخواهت را برای تبدیل انتخاب کن:' if lang == 'fa' else f'✅ <b>{len(vless_links)} configs found!</b> Select format:'),
            reply_markup=kb, parse_mode=enums.ParseMode.HTML
        )
        return

    # --- بخش پشتیبانی ---"""

bot_code = bot_code.replace(old_text_handler, new_text_handler)

# ب) تزریق گیرنده سیگنالِ دکمه‌های فرمت در روتر
callback_handler = """    if data.startswith('fmt_'):
        fmt = data.split('_')[1]
        links_list = states.get(uid, {}).get('links')
        if not links_list:
            await cq.answer('❌ لینک‌ها منقضی شده‌اند. لطفاً دوباره بفرستید.', show_alert=True)
            return
            
        await cq.answer('⏳ در حال تولید فایل...', show_alert=False)
        m = await cq.message.reply_text('⏳ در حال پردازش...' if lang == 'fa' else 'Processing...')
        
        import io
        if fmt == 'clash':
            content = lk.build_clash_yaml(links_list)
            bio = io.BytesIO(content.encode('utf-8'))
            bio.name = 'AutoVless_Clash.yaml'
            cap = '🧩 <b>پروفایل هوشمند Clash</b>'
        elif fmt == 'singbox':
            content = lk.build_singbox_json(links_list)
            bio = io.BytesIO(content.encode('utf-8'))
            bio.name = 'AutoVless_Singbox.json'
            cap = '📦 <b>پروفایل هوشمند Sing-box</b>'
        elif fmt == 'xray':
            content = lk.build_xray_json(links_list)
            bio = io.BytesIO(content.encode('utf-8'))
            bio.name = 'AutoVless_Xray.json'
            cap = '⚙️ <b>فایل استاندارد Xray-core</b>'
        elif fmt == 'b64':
            content = lk.build_sub_b64(links_list)
            bio = io.BytesIO(content.encode('utf-8'))
            bio.name = 'Subscription_B64.txt'
            cap = '🔗 <b>فایل اشتراک خام (Base64)</b>'
            
        await client.send_document(
            uid, bio, 
            caption=tx.sign(cap), 
            parse_mode=enums.ParseMode.HTML,
            reply_markup=kb_main(lang, bool(db.panel_of(uid)))
        )
        await m.delete()
        states.pop(uid, None)
        return

    if data == 'convert_link':"""

if "data.startswith('fmt_')" not in bot_code:
    bot_code = bot_code.replace("    if data == 'convert_link':", callback_handler)

with open(bot_path, 'w', encoding='utf-8') as f:
    f.write(bot_code)

print("Interactive Converter Menu Patch Applied Successfully!")
