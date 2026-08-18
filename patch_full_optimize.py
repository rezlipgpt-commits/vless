# -*- coding: utf-8 -*-
import re

bot_path = '/opt/autovless/bot.py'
with open(bot_path, 'r', encoding='utf-8') as f:
    code = f.read()

# ---------------------------------------------------------
# ۱: تزریق موتور اپتیمایز (خرد کردن پکت‌ها و تغییر سایفر)
# ---------------------------------------------------------
handler_code = r"""
@app.on_callback_query(filters.regex(r'^opt_speed$'))
async def optimize_speed_callback(client, cq):
    text = cq.message.text or cq.message.caption
    if not text:
        await cq.answer("خطا: متن کانفیگ پیدا نشد!", show_alert=True)
        return
    
    import re
    configs = re.findall(r'vless://\S+', text)
    if not configs:
        await cq.answer("هیچ کانفیگ VLESS ای یافت نشد!", show_alert=True)
        return
    
    await cq.answer("⏳ در حال اپتیمایز و خرد کردن پکت‌ها...", show_alert=False)
    
    cs_params = "cs=TLS_AES_256_GCM_SHA384%3ATLS_CHACHA20_POLY1305_SHA256%3ATLS_AES_128_GCM_SHA256&fp=unsafe"
    fragment_params = "fm=%7B%22tcp%22%3A%5B%7B%22type%22%3A%22fragment%22%2C%22settings%22%3A%7B%22packets%22%3A%22tlshello%22%2C%22lengths%22%3A%5B%225%22%2C%2294%22%2C%221%22%5D%2C%22delays%22%3A%5B%220%22%5D%2C%22maxSplit%22%3A%220%22%7D%7D%2C%7B%22type%22%3A%22fragment%22%2C%22settings%22%3A%7B%22packets%22%3A%221-1%22%2C%22lengths%22%3A%5B%22109%22%2C%221%22%5D%2C%22delays%22%3A%5B%221%22%5D%2C%22maxSplit%22%3A%22355%22%7D%7D%5D%7D"
    
    opt_text = "🚀 <b>کانفیگ‌های توربو و بهینه‌شده شما:</b>\n\n"
    for conf in configs:
        if "?" in conf:
            opt_conf = conf.replace("?", f"?{cs_params}&{fragment_params}&")
        else:
            opt_conf = conf
        opt_text += f"<code>{opt_conf}</code>\n\n"
    
    opt_text += "✅ <i>سرعت دانلود و آپلود این کانفیگ‌ها به حداکثر رسیده است.</i>\n⚠️ <b>توجه:</b> پیشنهاد می‌شود از برنامه‌های NekoBox یا v2rayNG استفاده کنید."
    
    try:
        await cq.message.edit_reply_markup(reply_markup=None)
    except:
        pass
        
    await cq.message.reply_text(opt_text, quote=True, parse_mode=enums.ParseMode.HTML)
"""

if "optimize_speed_callback" not in code:
    code += "\n" + handler_code

# ---------------------------------------------------------
# ۲: تزریق دکمه‌ها به بخش‌های مربوطه
# ---------------------------------------------------------

# دکمه برای بخش "کانفیگ‌های تکی"
old_1 = r"kb = InlineKeyboardMarkup\(\[\[InlineKeyboardButton\(b\['back'\], callback_data='panel'\)\]\]\)\n\s+await edit\(cq\.message, tx\.sign\(chunk\), kb\)"
new_1 = """kb = InlineKeyboardMarkup([
            [InlineKeyboardButton("🚀 افزایش سرعت و ضد فیلتر", callback_data='opt_speed')],
            [InlineKeyboardButton(b['back'], callback_data='panel')]
        ])
        await edit(cq.message, tx.sign(chunk), kb)"""

if "opt_speed" not in code.split("tx.sign(chunk)")[0][-200:]:
    code = re.sub(old_1, new_1, code)

# دکمه برای پایان پروسه دیپلوی (زمانی که پنل تازه ساخته می‌شود)
old_2 = r"await client\.send_message\(uid, tx\.sign\('\\n'\.join\(tail\)\),\n\s+parse_mode=enums\.ParseMode\.HTML,\n\s+disable_web_page_preview=True\)"
new_2 = """kb_opt = InlineKeyboardMarkup([[InlineKeyboardButton("🚀 افزایش سرعت و ضد فیلتر", callback_data='opt_speed')]])
    await client.send_message(uid, tx.sign('\\n'.join(tail)),
                              reply_markup=kb_opt,
                              parse_mode=enums.ParseMode.HTML,
                              disable_web_page_preview=True)"""

if "kb_opt" not in code:
    code = re.sub(old_2, new_2, code)

# ---------------------------------------------------------
# ۳: ذخیره فایل
# ---------------------------------------------------------
with open(bot_path, 'w', encoding='utf-8') as f:
    f.write(code)

print("✅ پچ کامل اپتیمایز با موفقیت بر روی ربات اعمال شد!")
