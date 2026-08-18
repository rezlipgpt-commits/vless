# -*- coding: utf-8 -*-
path = '/opt/autovless/bot.py'
with open(path, 'r', encoding='utf-8') as f:
    code = f.read()

# ۱. تزریق منطقِ کلیک روی دکمه (Router)
if "data == 'convert_link'" not in code:
    router_anchor = "    if data == 'home':"
    router_logic = """    if data == 'convert_link':
        states[uid] = {'mode': 'await_convert_link'}
        text = '🔄 <b>تبدیل کانفیگ‌های ساده به پروفایل هوشمند</b>\\n' + tx.LINE + '\\nلطفاً یک یا چند لینک کانفیگ (VLESS یا Trojan) را در یک پیام بفرستید.\\n\\n🤖 من آن‌ها را به هر فرمتی که بخواهید تبدیل می‌کنم!' if lang == 'fa' else '🔄 Send your VLESS/Trojan links.'
        kb = InlineKeyboardMarkup([[InlineKeyboardButton(BTN[lang]['back'], callback_data='home')]])
        await edit(cq.message, tx.sign(text), kb)
        return
        
    if data.startswith('fmt_'):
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

"""
    code = code.replace(router_anchor, router_logic + router_anchor)

# ۲. تزریق منطقِ دریافت متن و نمایش دکمه‌های فرمت (Text Handler)
if "await_convert_link" not in code:
    text_anchor = "    # --- بخش پشتیبانی ---"
    text_logic = """    # --- بخش تبدیل لینک ---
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
            [InlineKeyboardButton('🔗 فایل اشتراک استاندارد (Base64)', callback_data='fmt_b64')],
            [InlineKeyboardButton(BTN[lang]['back'], callback_data='home')]
        ])
        
        await message.reply_text(
            tx.sign(f'✅ <b>{len(vless_links)} کانفیگ با موفقیت شناسایی شد!</b>\\n\\n👇 حالا فرمت دلخواهت را برای تبدیل انتخاب کن:' if lang == 'fa' else f'✅ <b>{len(vless_links)} configs found!</b> Select format:'),
            reply_markup=kb, parse_mode=enums.ParseMode.HTML
        )
        return

"""
    code = code.replace(text_anchor, text_logic + text_anchor)

with open(path, 'w', encoding='utf-8') as f:
    f.write(code)

print("منطق دکمه تبدیل لینک و منوی فرمت‌ها با موفقیت به ربات تزریق شد!")
