# -*- coding: utf-8 -*-
import re

bot_path = '/opt/autovless/bot.py'
with open(bot_path, 'r', encoding='utf-8') as f:
    code = f.read()

# کدهای موتور واقعی پیام همگانی
new_broadcast = r"""        if mode == 'await_adm_broadcast':
            states.pop(uid, None)
            m = await message.reply_text("⏳ <b>در حال استخراج لیست کاربران دیتابیس...</b>", parse_mode=enums.ParseMode.HTML)
            import sqlite3, asyncio
            
            try:
                conn = sqlite3.connect('/opt/autovless/db.sqlite3')
                cursor = conn.cursor()
                users = []
                
                # جستجوی هوشمند در جداول دیتابیس برای استخراج آیدی‌ها
                for table in ['users', 'user', 'panel', 'profiles']:
                    try:
                        for col in ['uid', 'user_id', 'id']:
                            try:
                                res = cursor.execute(f"SELECT {col} FROM {table}").fetchall()
                                if res: 
                                    users.extend([r[0] for r in res])
                            except: pass
                    except: pass
                conn.close()
                
                users = list(set(users)) # حذف آیدی‌های تکراری
                if not users:
                    return await m.edit_text("❌ لیست کاربران در دیتابیس خالی است یا ساختار دیتابیس ناشناخته است.")
                
                await m.edit_text(f"⏳ <b>در حال ارسال پیام به {len(users)} کاربر...</b>\nلطفاً صبور باشید، این فرآیند به دلیل جلوگیری از مسدود شدن ربات توسط تلگرام (Anti-Spam) کمی زمان‌بر است.", parse_mode=enums.ParseMode.HTML)
                
                success, failed = 0, 0
                for user_id in users:
                    try:
                        # کپی کردن دقیق همان پیام ادمین (شامل عکس، فیلم، متن و...)
                        await client.copy_message(chat_id=user_id, from_chat_id=message.chat.id, message_id=message.id)
                        success += 1
                        await asyncio.sleep(0.05) # سیستم ضد اسپم تلگرام
                    except Exception:
                        failed += 1
                        
                await m.edit_text(f"✅ <b>پایان ارسال همگانی!</b>\n\n🎯 دریافت کردند: <code>{success}</code> نفر\n❌ بلاک کرده‌اند: <code>{failed}</code> نفر\n👥 کل مخاطبین: <code>{len(users)}</code> نفر", parse_mode=enums.ParseMode.HTML)
                
            except Exception as e:
                await m.edit_text(f"❌ خطای سیستم:\n<code>{str(e)}</code>", parse_mode=enums.ParseMode.HTML)
            return"""

# جایگزینی کدهای دکوری با کدهای واقعی
if "copy_message" not in code:
    new_code = re.sub(r"        if mode == 'await_adm_broadcast':.*?return", new_broadcast, code, flags=re.DOTALL)
    with open(bot_path, 'w', encoding='utf-8') as f:
        f.write(new_code)
    print("✅ موتور واقعی و هوشمندِ ارسال همگانی با موفقیت جایگزین شد!")
else:
    print("✅ سیستم ارسال همگانی واقعی از قبل نصب شده است.")
