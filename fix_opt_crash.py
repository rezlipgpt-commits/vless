# -*- coding: utf-8 -*-
import re

bot_path = '/opt/autovless/bot.py'
with open(bot_path, 'r', encoding='utf-8') as f:
    code = f.read()

# پیدا کردن بلوک قبلی و جایگزینی آن با نسخه ضدکِرَش
pattern = r"    if data == 'opt_speed':.*?        return"

new_engine = """    if data == 'opt_speed':
        try:
            text = cq.message.text or cq.message.caption
            import re
            configs = re.findall(r'vless://\\S+', text)
            await cq.answer('⏳ در حال خرد کردن پکت‌ها...', show_alert=False)
            
            cs_params = 'cs=TLS_AES_256_GCM_SHA384%3ATLS_CHACHA20_POLY1305_SHA256%3ATLS_AES_128_GCM_SHA256&fp=unsafe'
            fragment_params = 'fm=%7B%22tcp%22%3A%5B%7B%22type%22%3A%22fragment%22%2C%22settings%22%3A%7B%22packets%22%3A%22tlshello%22%2C%22lengths%22%3A%5B%225%22%2C%2294%22%2C%221%22%5D%2C%22delays%22%3A%5B%220%22%5D%2C%22maxSplit%22%3A%220%22%7D%7D%2C%7B%22type%22%3A%22fragment%22%2C%22settings%22%3A%7B%22packets%22%3A%221-1%22%2C%22lengths%22%3A%5B%22109%22%2C%221%22%5D%2C%22delays%22%3A%5B%221%22%5D%2C%22maxSplit%22%3A%22355%22%7D%7D%5D%7D'
            
            opt_text = '🚀 <b>کانفیگ‌های توربو و بهینه‌شده شما:</b>\\n\\n'
            for conf in configs:
                if '?' in conf:
                    opt_conf = conf.replace('?', f'?{cs_params}&{fragment_params}&')
                else:
                    opt_conf = conf
                
                # 🛡 سپر امنیتی: جلوگیری از کِرَش کردن HTML تلگرام
                safe_conf = opt_conf.replace('&', '&amp;').replace('<', '&lt;').replace('>', '&gt;')
                opt_text += f'<code>{safe_conf}</code>\\n\\n'
                
            opt_text += '✅ <i>سرعت دانلود و آپلود به حداکثر رسیده است.</i>\\n⚠️ <b>توجه:</b> فقط برای برنامه‌های NekoBox یا v2rayNG'
            
            try:
                # حذف دکمه بعد از اعمال تغییرات برای جلوگیری از اسپم
                await cq.message.edit_reply_markup(reply_markup=None)
            except:
                pass
                
            # ارسال کانفیگ جدید
            await client.send_message(cq.from_user.id, opt_text, parse_mode=enums.ParseMode.HTML)
            
        except Exception as e:
            # اگر خطایی رخ دهد، مستقیم در تلگرام به شما می‌گوید!
            await client.send_message(cq.from_user.id, f"❌ خطای سیستم:\\n<code>{str(e)}</code>", parse_mode=enums.ParseMode.HTML)
        return"""

new_code = re.sub(pattern, new_engine, code, flags=re.DOTALL)

with open(bot_path, 'w', encoding='utf-8') as f:
    f.write(new_code)

print("✅ باگ HTML تلگرام برطرف شد و موتور جدید با موفقیت تزریق شد!")
