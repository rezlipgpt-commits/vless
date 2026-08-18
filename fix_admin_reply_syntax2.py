# -*- coding: utf-8 -*-
import re

bot_path = '/opt/autovless/bot.py'
with open(bot_path, 'r', encoding='utf-8') as f:
    code = f.read()

# شکار دقیق رشته شکسته شده دوم و جایگزینی با فرمت یک‌تکه و امن
pattern = re.compile(r"await message\.reply_text\(f'❌\s*خطا در ارسال.*?<code>\{e\}</code>'\)", re.DOTALL)
fixed = "await message.reply_text(f'❌ خطا در ارسال (شاید کاربر ربات را بلاک کرده است):\\n<code>{e}</code>')"

code = pattern.sub(lambda m: fixed, code)

with open(bot_path, 'w', encoding='utf-8') as f:
    f.write(code)

print("✅ بریدگی دوم کد با موفقیت ترمیم شد!")
