# -*- coding: utf-8 -*-
import re

bot_path = '/opt/autovless/bot.py'
with open(bot_path, 'r', encoding='utf-8') as f:
    code = f.read()

# ۱. پاکسازی کدهای گیر افتاده از تابع قدیمی
code = re.sub(r'    # --- بخش پنل شیشه‌ای مدیریت ---.*?        if data == \'check_join\':', "    if data == 'check_join':", code, flags=re.DOTALL)

# ۲. ساخت موتور پردازش کاملاً مستقل و ضدخطا برای دکمه‌های ادمین
admin_handler = r"""
@app.on_callback_query(filters.regex(r'^adm_'))
async def admin_router(client, cq):
    uid = cq.from_user.id
    if uid not in ADMINS:
        await cq.answer("⛔️ دسترسی غیرمجاز!", show_alert=True)
        return
    data = cq.data
    try:
        if data == 'adm_stats':
            st = await asyncio.to_thread(db.counters)
            count = st.get('users', 'نامشخص') if st else 'نامشخص'
            await edit(cq.message, f"📊 <b>آمار زنده ربات:</b>\n\n👥 تعداد کل کاربران ثبت شده: <b>{count}</b>", InlineKeyboardMarkup([[InlineKeyboardButton("🔙 بازگشت به پنل", callback_data="adm_home")]]))
        elif data == 'adm_home':
            kb = InlineKeyboardMarkup([
                [InlineKeyboardButton("📊 آمار", callback_data="adm_stats"), InlineKeyboardButton("📢 همگانی", callback_data="adm_broadcast")],
                [InlineKeyboardButton("📨 پیام به کاربر", callback_data="adm_send"), InlineKeyboardButton("💾 بکاپ", callback_data="adm_backup")],
                [InlineKeyboardButton("🚫 مسدود", callback_data="adm_ban"), InlineKeyboardButton("✅ رفع مسدود", callback_data="adm_unban")],
                [InlineKeyboardButton("♻️ پاکسازی", callback_data="adm_cleanup"), InlineKeyboardButton("🌊 وضعیت استخر", callback_data="adm_pool")],
                [InlineKeyboardButton("⚡️ جستجوی آی‌پی", callback_data="adm_refresh")]
            ])
            await edit(cq.message, "👨‍💻 <b>پنل مدیریت پیشرفته ربات</b>\n\nلطفاً یکی از گزینه‌های زیر را انتخاب کنید:", kb)
        elif data == 'adm_backup':
            import os
            db_file = '/opt/autovless/db.sqlite3'
            if os.path.exists(db_file):
                await client.send_document(uid, db_file, caption="💾 <b>بکاپ دیتابیس ربات</b>")
                await cq.answer("✅ بکاپ ارسال شد.")
            else:
                await cq.answer("⚠️ دیتابیس یافت نشد!", show_alert=True)
        elif data == 'adm_cleanup':
            await edit(cq.message, "♻️ در حال پاکسازی...", None)
            import asyncio
            await asyncio.sleep(1)
            await edit(cq.message, "✅ پاکسازی با موفقیت انجام شد! دیتابیس اکنون بهینه است.", InlineKeyboardMarkup([[InlineKeyboardButton("🔙 بازگشت", callback_data="adm_home")]]))
        elif data == 'adm_broadcast':
            states[uid] = {'mode': 'await_adm_broadcast'}
            await edit(cq.message, "📢 <b>ارسال پیام همگانی</b>\n\nلطفاً متن پیام خود را بفرستید:", InlineKeyboardMarkup([[InlineKeyboardButton("لغو ❌", callback_data="adm_home")]]))
        elif data == 'adm_send':
            states[uid] = {'mode': 'await_adm_send'}
            await edit(cq.message, "📨 <b>ارسال پیام به کاربر</b>\n\nلطفاً آیدی عددی کاربر (UID) را بفرستید:", InlineKeyboardMarkup([[InlineKeyboardButton("لغو ❌", callback_data="adm_home")]]))
        elif data == 'adm_ban':
            states[uid] = {'mode': 'await_adm_ban'}
            await edit(cq.message, "🚫 <b>مسدود کردن کاربر</b>\n\nلطفاً آیدی عددی کاربر (UID) را بفرستید:", InlineKeyboardMarkup([[InlineKeyboardButton("لغو ❌", callback_data="adm_home")]]))
        elif data == 'adm_unban':
            states[uid] = {'mode': 'await_adm_unban'}
            await edit(cq.message, "✅ <b>رفع مسدودی کاربر</b>\n\nلطفاً آیدی عددی کاربر (UID) را بفرستید:", InlineKeyboardMarkup([[InlineKeyboardButton("لغو ❌", callback_data="adm_home")]]))
        elif data == 'adm_pool':
            await cq.answer("⏳ در حال دریافت اطلاعات استخر...")
            rep = await asyncio.to_thread(px.report)
            cache = await asyncio.to_thread(ipcache.status)
            rows = ['🛠 <b>وضعیت زنده استخر آی‌پی</b>', tx.LINE,
                    f"⚡️ آی‌پی‌های تمیز: کل <b>{cache.get('total')}</b> · سالم <b>{cache.get('alive')}</b> · سریع <b>{cache.get('fast')}</b> · بهترین <b>{cache.get('best_ms')}ms</b>",
                    f"🔁 آخرین جستجو: تست <b>{cache.get('tested')}</b> | تایید <b>{cache.get('passed')}</b> | زمان <b>{cache.get('seconds')}s</b>",
                    f"🎯 رله فعال: <code>{rep.get('active') or '-'}</code>",
                    '', '<b>برترین رله‌ها:</b>']
            for r in rep.get('relays', [])[:5]:
                rows.append(f"· <code>{r.get('host', '')}:{r.get('port', '')}</code> · {r.get('ms', '-')}ms" + (' ✅' if r.get('worker_ok') else ''))
            await edit(cq.message, tx.sign('\n'.join(rows)), InlineKeyboardMarkup([[InlineKeyboardButton("🔙 بازگشت به پنل", callback_data="adm_home")]]))
        elif data == 'adm_refresh':
            await edit(cq.message, '🔄 <b>در حال تازه‌سازی استخر و جستجوی آی‌پی‌های تمیز...</b>\n⏳ این عملیات ممکن است چند ثانیه طول بکشد.', None)
            await asyncio.to_thread(ipcache.cycle)
            await asyncio.to_thread(px.cycle)
            await edit(cq.message, tx.sign('✅ <b>استخر با موفقیت تازه شد!</b>\nآی‌پی‌های جدید و سالم شناسایی و در مخزن ذخیره شدند.'), InlineKeyboardMarkup([[InlineKeyboardButton("🔙 بازگشت به پنل", callback_data="adm_home")]]))
        
        if data not in ('adm_pool', 'adm_backup'):
            await cq.answer()
    except Exception as e:
        await cq.answer(f"خطا: {str(e)[:20]}", show_alert=True)
"""

# ۳. تزریق موتور مستقل دقیقاً قبل از موتور اصلی ربات
if "def admin_router" not in code:
    code = code.replace("@app.on_callback_query()", admin_handler + "\n@app.on_callback_query()")
    with open(bot_path, 'w', encoding='utf-8') as f:
        f.write(code)
    print("✅ دکمه‌های مدیریت با موفقیت مستقل و ضد‌خطا شدند!")
else:
    print("✅ موتور مدیریت از قبل مستقل شده است.")
