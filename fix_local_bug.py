# -*- coding: utf-8 -*-
bot_path = '/opt/autovless/bot.py'
with open(bot_path, 'r', encoding='utf-8') as f:
    code = f.read()

# حذف ایمپورت‌های داخل تابع که باعث تداخل و ارور می‌شدند
code = code.replace("            import os\n            db_file =", "            db_file =")
code = code.replace("            import asyncio\n            await asyncio.sleep", "            await asyncio.sleep")

with open(bot_path, 'w', encoding='utf-8') as f:
    f.write(code)

print("✅ باگ متغیرهای محلی (Local Variable) با موفقیت جراحی شد!")
