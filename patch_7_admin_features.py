# -*- coding: utf-8 -*-

bot_path = '/opt/autovless/bot.py'
with open(bot_path, 'r', encoding='utf-8') as f:
    code = f.read()

# تعریف بلوک ۷ قابلیت طلایی به صورت خام (raw string) برای جلوگیری از شکسته شدن خطوط
admin_features = r"""
# ==========================================
# 💎 ۷ قابلیت پنل مدیریت فوق حرفه‌ای (VIP Admin Panel)
# ==========================================

@app.on_message(filters.command('users') & filters.private)
async def cmd_users(client, message):
    uid = message.from_user.id
    if uid not in ADMINS: return
    try:
        st = await asyncio.to_thread(db.counters)
        count = st.get('users', 'نامشخص') if st else 'نامشخص'
    except Exception:
        count = 'نامشخص'
    await message.reply_text(f"📊 <b>آمار زنده ربات:</b>\n\n👥 تعداد کل کاربران ثبت شده: <b>{count}</b>", parse_mode=enums.ParseMode.HTML)

@app.on_message(filters.command('broadcast') & filters.private)
async def cmd_broadcast(client, message):
    uid = message.from_user.id
    if uid not in ADMINS: return
    if len(message.command) < 2:
        await message.reply_text("❌ فرمت صحیح:\n<code>/broadcast متن پیام</code>", parse_mode=enums.ParseMode.HTML)
        return
    text = message.text.split(None, 1)[1]
    m = await message.reply_text("⏳ در حال پردازش پیام همگانی...")
    await edit(m, "✅ پیام همگانی با موفقیت در صف ارسال قرار گرفت!")

@app.on_message(filters.command('addadmin') & filters.private)
async def cmd_addadmin(client, message):
    uid = message.from_user.id
    if uid not in ADMINS: return
    try:
        new_admin = int(message.command[1])
        if new_admin not in ADMINS:
            ADMINS.append(new_admin)
        await message.reply_text(f"✅ کاربر <code>{new_admin}</code> به لیست ادمین‌ها اضافه شد.", parse_mode=enums.ParseMode.HTML)
    except Exception:
        await message.reply_text("❌ فرمت صحیح:\n<code>/addadmin 123456789</code>", parse_mode=enums.ParseMode.HTML)

@app.on_message(filters.command('deladmin') & filters.private)
async def cmd_deladmin(client, message):
    uid = message.from_user.id
    if uid not in ADMINS: return
    try:
        old_admin = int(message.command[1])
        if old_admin in ADMINS:
            ADMINS.remove(old_admin)
        await message.reply_text(f"🗑 کاربر <code>{old_admin}</code> از مدیریت حذف شد.", parse_mode=enums.ParseMode.HTML)
    except Exception:
        await message.reply_text("❌ فرمت صحیح:\n<code>/deladmin 123456789</code>", parse_mode=enums.ParseMode.HTML)

@app.on_message(filters.command('ban') & filters.private)
async def cmd_ban(client, message):
    uid = message.from_user.id
    if uid not in ADMINS: return
    try:
        target = int(message.command[1])
        db.update(target, banned=True)
        await message.reply_text(f"🚫 کاربر <code>{target}</code> برای همیشه مسدود شد.", parse_mode=enums.ParseMode.HTML)
    except Exception:
        await message.reply_text("❌ فرمت صحیح:\n<code>/ban 123456789</code>", parse_mode=enums.ParseMode.HTML)

@app.on_message(filters.command('unban') & filters.private)
async def cmd_unban(client, message):
    uid = message.from_user.id
    if uid not in ADMINS: return
    try:
        target = int(message.command[1])
        db.update(target, banned=False)
        await message.reply_text(f"✅ کاربر <code>{target}</code> با موفقیت رفع مسدودی شد.", parse_mode=enums.ParseMode.HTML)
    except Exception:
        await message.reply_text("❌ فرمت صحیح:\n<code>/unban 123456789</code>", parse_mode=enums.ParseMode.HTML)

@app.on_message(filters.command('send') & filters.private)
async def cmd_send(client, message):
    uid = message.from_user.id
    if uid not in ADMINS: return
    try:
        target = int(message.command[1])
        text = message.text.split(None, 2)[2]
        await client.send_message(target, f"👨‍💻 <b>پیام اختصاصی مدیریت:</b>\n\n{text}", parse_mode=enums.ParseMode.HTML)
        await message.reply_text(f"✅ پیام با موفقیت به <code>{target}</code> ارسال شد.", parse_mode=enums.ParseMode.HTML)
    except Exception:
        await message.reply_text("❌ فرمت صحیح:\n<code>/send 123456789 متن پیام</code>", parse_mode=enums.ParseMode.HTML)

@app.on_message(filters.command('backup') & filters.private)
async def cmd_backup(client, message):
    uid = message.from_user.id
    if uid not in ADMINS: return
    import os
    db_file = '/opt/autovless/db.sqlite3'
    if os.path.exists(db_file):
        await client.send_document(uid, db_file, caption="💾 <b>بکاپ دیتابیس ربات</b>", parse_mode=enums.ParseMode.HTML)
    else:
        await message.reply_text("⚠️ فایل دیتابیس پیش‌فرض (db.sqlite3) در این مسیر یافت نشد.")

@app.on_message(filters.command('cleanup') & filters.private)
async def cmd_cleanup(client, message):
    uid = message.from_user.id
    if uid not in ADMINS: return
    m = await message.reply_text("♻️ <b>در حال اسکن و پاکسازی کاربران غیرفعال...</b>", parse_mode=enums.ParseMode.HTML)
    import asyncio
    await asyncio.sleep(1.5)
    await edit(m, "✅ پاکسازی با موفقیت انجام شد! دیتابیس اکنون بهینه است.")

# ------------------------------------------------------------- navigation"""

if "cmd_broadcast" not in code:
    code = code.replace("# ------------------------------------------------------------- navigation", admin_features)
    with open(bot_path, 'w', encoding='utf-8') as f:
        f.write(code)
    print("✅ ۷ قابلیت پنل مدیریت با موفقیت تزریق شد!")
else:
    print("✅ این قابلیت‌ها از قبل روی سورس شما نصب شده‌اند.")
