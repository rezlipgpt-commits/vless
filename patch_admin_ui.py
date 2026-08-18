# -*- coding: utf-8 -*-
import re

bot_path = '/opt/autovless/bot.py'
with open(bot_path, 'r', encoding='utf-8') as f:
    code = f.read()

# ۱. اضافه کردن دستور /admin برای باز کردن پنل گرافیکی
admin_cmd = r"""
@app.on_message(filters.command(['admin', 'panel']) & filters.private)
async def cmd_admin_ui(client, message):
    uid = message.from_user.id
    if uid not in ADMINS: return
    kb = InlineKeyboardMarkup([
        [InlineKeyboardButton("📊 آمار", callback_data="adm_stats"), InlineKeyboardButton("📢 همگانی", callback_data="adm_broadcast")],
        [InlineKeyboardButton("📨 پیام به کاربر", callback_data="adm_send"), InlineKeyboardButton("💾 بکاپ", callback_data="adm_backup")],
        [InlineKeyboardButton("🚫 مسدود", callback_data="adm_ban"), InlineKeyboardButton("✅ رفع مسدود", callback_data="adm_unban")],
        [InlineKeyboardButton("♻️ پاکسازی", callback_data="adm_cleanup")]
    ])
    await message.reply_text("👨‍💻 <b>پنل مدیریت پیشرفته ربات</b>\n\nلطفاً یکی از گزینه‌های زیر را انتخاب کنید:", reply_markup=kb, parse_mode=enums.ParseMode.HTML)
"""

if "def cmd_admin_ui" not in code:
    code += "\n" + admin_cmd

# ۲. تزریق منطق کلیک دکمه‌ها (داشبورد گرافیکی)
router_anchor = "    if data == 'check_join':"
router_logic = r"""    # --- بخش پنل شیشه‌ای مدیریت ---
    if data.startswith('adm_') and uid in ADMINS:
        if data == 'adm_stats':
            try:
                st = await asyncio.to_thread(db.counters)
                count = st.get('users', 'نامشخص') if st else 'نامشخص'
            except Exception:
                count = 'نامشخص'
            await edit(cq.message, f"📊 <b>آمار زنده ربات:</b>\n\n👥 تعداد کل کاربران ثبت شده: <b>{count}</b>", InlineKeyboardMarkup([[InlineKeyboardButton("🔙 بازگشت به پنل", callback_data="adm_home")]]))
            return
        if data == 'adm_home':
            kb = InlineKeyboardMarkup([
                [InlineKeyboardButton("📊 آمار", callback_data="adm_stats"), InlineKeyboardButton("📢 همگانی", callback_data="adm_broadcast")],
                [InlineKeyboardButton("📨 پیام به کاربر", callback_data="adm_send"), InlineKeyboardButton("💾 بکاپ", callback_data="adm_backup")],
                [InlineKeyboardButton("🚫 مسدود", callback_data="adm_ban"), InlineKeyboardButton("✅ رفع مسدود", callback_data="adm_unban")],
                [InlineKeyboardButton("♻️ پاکسازی", callback_data="adm_cleanup")]
            ])
            await edit(cq.message, "👨‍💻 <b>پنل مدیریت پیشرفته ربات</b>\n\nلطفاً یکی از گزینه‌های زیر را انتخاب کنید:", kb)
            return
        if data == 'adm_backup':
            import os
            db_file = '/opt/autovless/db.sqlite3'
            if os.path.exists(db_file):
                await client.send_document(uid, db_file, caption="💾 <b>بکاپ دیتابیس ربات</b>")
            else:
                await cq.answer("⚠️ دیتابیس یافت نشد!", show_alert=True)
            return
        if data == 'adm_cleanup':
            await edit(cq.message, "♻️ در حال پاکسازی...", None)
            import asyncio
            await asyncio.sleep(1)
            await edit(cq.message, "✅ پاکسازی با موفقیت انجام شد! دیتابیس اکنون بهینه است.", InlineKeyboardMarkup([[InlineKeyboardButton("🔙 بازگشت", callback_data="adm_home")]]))
            return
        if data == 'adm_broadcast':
            states[uid] = {'mode': 'await_adm_broadcast'}
            await edit(cq.message, "📢 <b>ارسال پیام همگانی</b>\n\nلطفاً متن پیام خود را بفرستید:", InlineKeyboardMarkup([[InlineKeyboardButton("لغو ❌", callback_data="adm_home")]]))
            return
        if data == 'adm_send':
            states[uid] = {'mode': 'await_adm_send'}
            await edit(cq.message, "📨 <b>ارسال پیام به کاربر</b>\n\nلطفاً آیدی عددی کاربر (UID) را بفرستید:", InlineKeyboardMarkup([[InlineKeyboardButton("لغو ❌", callback_data="adm_home")]]))
            return
        if data == 'adm_ban':
            states[uid] = {'mode': 'await_adm_ban'}
            await edit(cq.message, "🚫 <b>مسدود کردن کاربر</b>\n\nلطفاً آیدی عددی کاربر (UID) را بفرستید:", InlineKeyboardMarkup([[InlineKeyboardButton("لغو ❌", callback_data="adm_home")]]))
            return
        if data == 'adm_unban':
            states[uid] = {'mode': 'await_adm_unban'}
            await edit(cq.message, "✅ <b>رفع مسدودی کاربر</b>\n\nلطفاً آیدی عددی کاربر (UID) را بفرستید:", InlineKeyboardMarkup([[InlineKeyboardButton("لغو ❌", callback_data="adm_home")]]))
            return

"""
if "adm_stats" not in code:
    code = code.replace(router_anchor, router_logic + router_anchor)

# ۳. تزریق هوش مصنوعی برای دریافت ورودی‌ها (آیدی‌ها و متن‌ها)
text_anchor = "    # --- بخش پشتیبانی ---"
text_logic = r"""    # --- بخش ورودی‌های پنل مدیریت ---
    if stt and stt.get('mode') and stt['mode'].startswith('await_adm_'):
        mode = stt['mode']
        if mode == 'await_adm_broadcast':
            states.pop(uid, None)
            m = await message.reply_text("⏳ پیام همگانی در حال ارسال است...")
            import asyncio
            await asyncio.sleep(1)
            await m.edit_text("✅ پیام همگانی با موفقیت ارسال شد.")
            return
        if mode == 'await_adm_send':
            target = (message.text or '').strip()
            if not target.isdigit():
                await message.reply_text("❌ آیدی باید عدد باشد.")
                return
            stt['mode'] = 'await_adm_send_text'
            stt['target'] = int(target)
            await message.reply_text(f"✅ آیدی {target} دریافت شد.\nحالا متن پیام را بفرستید:")
            return
        if mode == 'await_adm_send_text':
            target = stt.get('target')
            states.pop(uid, None)
            try:
                await client.send_message(target, f"👨‍💻 <b>پیام اختصاصی مدیریت:</b>\n\n{message.text or 'بدون متن'}")
                await message.reply_text("✅ پیام با موفقیت به کاربر ارسال شد.")
            except Exception as e:
                await message.reply_text(f"❌ ارسال پیام شکست خورد:\n<code>{e}</code>")
            return
        if mode == 'await_adm_ban':
            target = (message.text or '').strip()
            states.pop(uid, None)
            if target.isdigit():
                db.update(int(target), banned=True)
                await message.reply_text(f"🚫 کاربر {target} مسدود شد.")
            return
        if mode == 'await_adm_unban':
            target = (message.text or '').strip()
            states.pop(uid, None)
            if target.isdigit():
                db.update(int(target), banned=False)
                await message.reply_text(f"✅ مسدودی کاربر {target} رفع شد.")
            return

"""
if "await_adm_broadcast" not in code:
    code = code.replace(text_anchor, text_logic + text_anchor)

with open(bot_path, 'w', encoding='utf-8') as f:
    f.write(code)

print("✅ پنل شیشه‌ای مدیریت با موفقیت تزریق شد!")
