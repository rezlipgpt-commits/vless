# -*- coding: utf-8 -*-
import re

bot_path = '/opt/autovless/bot.py'
with open(bot_path, 'r', encoding='utf-8') as f:
    code = f.read()

# پیدا کردن لنگرگاه دریافت متن
old_anchor = """@app.on_message(filters.private & filters.text)
async def on_text(client, message):
    uid = message.from_user.id
    stt = states.get(uid)
    lang = L(uid)"""

# تزریق گیرنده ریپلای ادمین
new_logic = """@app.on_message(filters.private & filters.text)
async def on_text(client, message):
    uid = message.from_user.id
    stt = states.get(uid)
    lang = L(uid)
    
    # --- بخش پاسخ مدیریت به کاربران ---
    if uid in ADMINS and message.reply_to_message:
        import re
        # استخراج آیدی کاربر از پیام اصلی با رجکس
        match = re.search(r'آیدی:\s*(\d+)', message.reply_to_message.text or '')
        if match:
            target_uid = int(match.group(1))
            reply_text = f"👨‍💻 <b>پاسخ پشتیبانی:</b>\n\n{message.text}"
            try:
                await client.send_message(target_uid, reply_text, parse_mode=enums.ParseMode.HTML)
                await message.reply_text('✅ پاسخ شما در پی‌وی به کاربر تحویل داده شد.')
            except Exception as e:
                await message.reply_text(f'❌ خطا در ارسال (شاید کاربر ربات را بلاک کرده است):\n<code>{e}</code>')
            return"""

if "پاسخ مدیریت به کاربران" not in code:
    code = code.replace(old_anchor, new_logic)
    with open(bot_path, 'w', encoding='utf-8') as f:
        f.write(code)
    print("✅ سیستم پاسخگویی ادمین با موفقیت تزریق شد!")
else:
    print("✅ این سیستم از قبل فعال است.")
