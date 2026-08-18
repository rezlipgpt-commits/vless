# -*- coding: utf-8 -*-
bot_path = '/opt/autovless/bot.py'
with open(bot_path, 'r', encoding='utf-8') as f:
    code = f.read()

opt_engine = r"""
@app.on_callback_query(filters.regex(r'^opt_speed$'))
async def optimize_speed_callback(client, cq):
    try:
        text = cq.message.text or cq.message.caption
        import re, asyncio
        configs = re.findall(r'vless://\S+', text)
        if not configs:
            return await cq.answer('هیچ کانفیگی پیدا نشد!', show_alert=True)
        
        await cq.answer('⏳ در حال بهینه‌سازی کانفیگ...', show_alert=False)
        
        messages_to_send = []
        current_msg = "🚀 <b>کانفیگ‌های توربو و سازگار با v2rayNG:</b>\n\n"
        
        for conf in configs:
            # پاک کردن fp و alpn قبلی برای جلوگیری از تداخل و ارور در v2rayNG
            clean_conf = re.sub(r"&fp=[^&#]*", "", conf)
            clean_conf = re.sub(r"&alpn=[^&#]*", "", clean_conf)
            
            # تزریق پارامترهای بهینه، ایمن و پرسرعت مخصوص v2rayNG
            payload = "fp=random&alpn=h2,http%2F1.1"
            new_url = clean_conf.replace("?", f"?{payload}&") if "?" in clean_conf else clean_conf
            
            # سپر امنیتی برای HTML تلگرام
            safe_url = new_url.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")
            chunk = f"<code>{safe_url}</code>\n\n"
            
            # مدیریت هوشمند پیام‌های طولانی
            if len(current_msg) + len(chunk) > 3800:
                messages_to_send.append(current_msg)
                current_msg = chunk
            else:
                current_msg += chunk
                
        current_msg += "✅ <i>پینگ و سرعت برای v2rayNG بهینه‌سازی شد.</i>\n💡 <b>نکته مهم:</b> برای فعال‌سازی ضد فیلتر (فرگمنت) در v2rayNG، به منوی Settings برنامه رفته و گزینه <b>Enable Fragment</b> را روشن کنید."
        messages_to_send.append(current_msg)
        
        try:
            await cq.message.edit_reply_markup(reply_markup=None)
        except:
            pass
            
        for msg in messages_to_send:
            await client.send_message(cq.from_user.id, msg, parse_mode=enums.ParseMode.HTML)
            await asyncio.sleep(0.3)
            
    except Exception as e:
        await client.send_message(cq.from_user.id, f"❌ خطا:\n<code>{str(e)}</code>", parse_mode=enums.ParseMode.HTML)
"""

if "optimize_speed_callback" not in code:
    code = code.replace("# ------------------------------------------------------------- navigation", "# ------------------------------------------------------------- navigation\n" + opt_engine)

old_btn1 = "kb = InlineKeyboardMarkup([[InlineKeyboardButton(b['back'], callback_data='panel')]])\n        await edit(cq.message, tx.sign(chunk), kb)"
new_btn1 = "kb = InlineKeyboardMarkup([[InlineKeyboardButton('🚀 بهینه‌سازی v2rayNG (ضد فیلتر)', callback_data='opt_speed')], [InlineKeyboardButton(b['back'], callback_data='panel')]])\n        await edit(cq.message, tx.sign(chunk), kb)"
code = code.replace(old_btn1, new_btn1)

old_btn2 = "await client.send_message(uid, tx.sign('\\n'.join(tail)),\n                              parse_mode=enums.ParseMode.HTML,\n                              disable_web_page_preview=True)"
new_btn2 = "kb_opt = InlineKeyboardMarkup([[InlineKeyboardButton('🚀 بهینه‌سازی v2rayNG (ضد فیلتر)', callback_data='opt_speed')]])\n    await client.send_message(uid, tx.sign('\\n'.join(tail)), reply_markup=kb_opt, parse_mode=enums.ParseMode.HTML, disable_web_page_preview=True)"
code = code.replace(old_btn2, new_btn2)

with open(bot_path, 'w', encoding='utf-8') as f:
    f.write(code)
    
print("✅ موتور بهینه‌ساز v2rayNG با موفقیت روی ربات نصب شد!")
