# -*- coding: utf-8 -*-
bot_path = '/opt/autovless/bot.py'
with open(bot_path, 'r', encoding='utf-8') as f:
    code = f.read()

# استفاده از کاراکتر r در ابتدای رشته برای جلوگیری از خراب شدن \n
opt_engine = r"""
@app.on_callback_query(filters.regex(r'^opt_speed$'))
async def optimize_speed_callback(client, cq):
    try:
        text = cq.message.text or cq.message.caption
        import re, asyncio
        configs = re.findall(r'vless://\S+', text)
        if not configs:
            return await cq.answer('هیچ کانفیگی پیدا نشد!', show_alert=True)
        
        await cq.answer('⏳ در حال خرد کردن پکت‌ها...', show_alert=False)
        
        payload = "cs=TLS_AES_256_GCM_SHA384%3ATLS_CHACHA20_POLY1305_SHA256%3ATLS_AES_128_GCM_SHA256&fp=unsafe&fm=%7B%22tcp%22%3A%5B%7B%22type%22%3A%22fragment%22%2C%22settings%22%3A%7B%22packets%22%3A%22tlshello%22%2C%22lengths%22%3A%5B%225%22%2C%2294%22%2C%221%22%5D%2C%22delays%22%3A%5B%220%22%5D%2C%22maxSplit%22%3A%220%22%7D%7D%2C%7B%22type%22%3A%22fragment%22%2C%22settings%22%3A%7B%22packets%22%3A%221-1%22%2C%22lengths%22%3A%5B%22109%22%2C%221%22%5D%2C%22delays%22%3A%5B%221%22%5D%2C%22maxSplit%22%3A%22355%22%7D%7D%5D%7D"
        
        messages_to_send = []
        current_msg = "🚀 <b>کانفیگ‌های توربو و بهینه‌شده:</b>\n\n"
        
        for conf in configs:
            new_url = conf.replace("?", f"?{payload}&") if "?" in conf else conf
            safe_url = new_url.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")
            chunk = f"<code>{safe_url}</code>\n\n"
            
            # تقسیم پیام‌ها در صورت طولانی شدن (بیشتر از ۳۸۰۰ کاراکتر)
            if len(current_msg) + len(chunk) > 3800:
                messages_to_send.append(current_msg)
                current_msg = chunk
            else:
                current_msg += chunk
                
        current_msg += "✅ <i>سرعت دانلود و آپلود به حداکثر رسید.</i>\n⚠️ <b>توجه:</b> فقط برای کلاینت NekoBox یا v2rayNG"
        messages_to_send.append(current_msg)
        
        try:
            await cq.message.edit_reply_markup(reply_markup=None)
        except:
            pass
            
        # ارسال کانفیگ‌ها به ترتیب
        for msg in messages_to_send:
            await client.send_message(cq.from_user.id, msg, parse_mode=enums.ParseMode.HTML)
            await asyncio.sleep(0.3)
            
    except Exception as e:
        await client.send_message(cq.from_user.id, f"❌ خطا:\n<code>{str(e)}</code>", parse_mode=enums.ParseMode.HTML)
"""

if "optimize_speed_callback" not in code:
    code = code.replace("# ------------------------------------------------------------- navigation", "# ------------------------------------------------------------- navigation\n" + opt_engine)

old_btn1 = "kb = InlineKeyboardMarkup([[InlineKeyboardButton(b['back'], callback_data='panel')]])\n        await edit(cq.message, tx.sign(chunk), kb)"
new_btn1 = "kb = InlineKeyboardMarkup([[InlineKeyboardButton('🚀 افزایش سرعت و ضد فیلتر', callback_data='opt_speed')], [InlineKeyboardButton(b['back'], callback_data='panel')]])\n        await edit(cq.message, tx.sign(chunk), kb)"
code = code.replace(old_btn1, new_btn1)

old_btn2 = "await client.send_message(uid, tx.sign('\\n'.join(tail)),\n                              parse_mode=enums.ParseMode.HTML,\n                              disable_web_page_preview=True)"
new_btn2 = "kb_opt = InlineKeyboardMarkup([[InlineKeyboardButton('🚀 افزایش سرعت و ضد فیلتر', callback_data='opt_speed')]])\n    await client.send_message(uid, tx.sign('\\n'.join(tail)), reply_markup=kb_opt, parse_mode=enums.ParseMode.HTML, disable_web_page_preview=True)"
code = code.replace(old_btn2, new_btn2)

with open(bot_path, 'w', encoding='utf-8') as f:
    f.write(code)
    
print("✅ باگ دستوری برطرف شد و ربات آماده سرویس‌دهی است!")
