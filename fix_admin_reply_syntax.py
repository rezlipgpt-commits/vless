# -*- coding: utf-8 -*-
import re

bot_path = '/opt/autovless/bot.py'
with open(bot_path, 'r', encoding='utf-8') as f:
    code = f.read()

# پیدا کردن رشته‌ی شکسته شده و جایگزینی با فرمت یک‌تکه و امن
pattern = re.compile(r'reply_text = f"👨‍💻 <b>پاسخ پشتیبانی:</b>.*?\{message\.text\}"', re.DOTALL)
safe_string = "reply_text = f'👨‍💻 <b>پاسخ پشتیبانی:</b>\\n\\n{message.text}'"

code = pattern.sub(lambda m: safe_string, code)

with open(bot_path, 'w', encoding='utf-8') as f:
    f.write(code)

print("✅ بریدگی کد با موفقیت ترمیم شد!")
