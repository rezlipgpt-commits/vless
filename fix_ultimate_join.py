# -*- coding: utf-8 -*-
import re

bot_path = '/opt/autovless/bot.py'
with open(bot_path, 'r', encoding='utf-8') as f:
    code = f.read()

# ۱. موتور هوشمند بررسی عضویت با هندلینگ دقیق ارورهای Pyrogram
is_member_new = """async def is_member(client, uid):
    if not FORCE_JOIN: return True
    if uid in ADMINS: return True
    
    # تست کانال اول
    try:
        cid1 = CHANNEL_ID if str(CHANNEL_ID).startswith('@') or str(CHANNEL_ID).startswith('-100') else '@' + str(CHANNEL_ID)
        m1 = await client.get_chat_member(cid1, uid)
        if getattr(m1, 'status', None) in (enums.ChatMemberStatus.BANNED, enums.ChatMemberStatus.LEFT, enums.ChatMemberStatus.RESTRICTED):
            return False
    except Exception:
        return False # اگر ارور داد یعنی طرف تو کانال نیست!
        
    # تست کانال دوم
    try:
        from config import CHANNEL_ID_2
        if CHANNEL_ID_2:
            cid2 = CHANNEL_ID_2 if str(CHANNEL_ID_2).startswith('@') or str(CHANNEL_ID_2).startswith('-100') else '@' + str(CHANNEL_ID_2)
            m2 = await client.get_chat_member(cid2, uid)
            if getattr(m2, 'status', None) in (enums.ChatMemberStatus.BANNED, enums.ChatMemberStatus.LEFT, enums.ChatMemberStatus.RESTRICTED):
                return False
    except ImportError:
        pass
    except Exception:
        return False # عدم حضور در کانال دوم
        
    return True
"""
code = re.sub(r'async def is_member\(client, uid\):.*?(?=\ndef |\n@app)', is_member_new, code, flags=re.DOTALL)

# ۲. طراحی دکمه‌های شیشه‌ای زیبا
kb_join_new = """def kb_join(lang):
    rows = []
    try:
        cid1 = CHANNEL_ID if str(CHANNEL_ID).startswith('@') or str(CHANNEL_ID).startswith('-100') else '@' + str(CHANNEL_ID)
        rows.append([InlineKeyboardButton("💎 عضویت در کانال اول", url='https://t.me/' + cid1.lstrip('@'))])
    except: pass
    
    try:
        from config import CHANNEL_ID_2
        if CHANNEL_ID_2:
            cid2 = CHANNEL_ID_2 if str(CHANNEL_ID_2).startswith('@') or str(CHANNEL_ID_2).startswith('-100') else '@' + str(CHANNEL_ID_2)
            rows.append([InlineKeyboardButton("🚀 کانال دوم (@asrnovin_ir)", url='https://t.me/' + cid2.lstrip('@'))])
    except ImportError: pass
    
    rows.append([InlineKeyboardButton("✅ تأیید عضویت", callback_data='check_join')])
    return InlineKeyboardMarkup(rows)
"""
code = re.sub(r'def kb_join\(lang\):.*?(?=\ndef |\n@app)', kb_join_new, code, flags=re.DOTALL)

# ۳. هندلر پاپ‌آپ‌های اختصاصی برای دکمه تأیید عضویت
check_join_new = """    if data == 'check_join':
        if await is_member(client, uid):
            st = await asyncio.to_thread(snapshot)
            await cq.answer('🎉 عضویت شما تایید شد! خیلی خوش اومدی 🌹', show_alert=True)
            await edit(cq.message, tx.welcome(lang, cq.from_user.first_name or '', st), kb_main(lang, bool(db.panel_of(uid))))
        else:
            await cq.answer('⚠️ عزیز دل، ربات متوجه شد هنوز توی هر دو کانال نیستی!\\n\\n👀 اول روی دکمه‌های بالا بزن و جوین شو، بعد برگرد اینجا تایید رو بزن.', show_alert=True)
        return
"""
code = re.sub(r"    if data == 'check_join':.*?(?=\n    if FORCE_JOIN|\n    if data\.startswith)", check_join_new, code, flags=re.DOTALL)

# ۴. پیام خوش‌آمدگویی و دعوتنامه زیبا (بخش روتر)
force_join_new = """    if FORCE_JOIN and not await is_member(client, uid):
        msg_text = "👋 <b>سلام دوست من!</b>\\n\\n🔒 برای اینکه بتونی از امکانات ربات استفاده کنی، لطفا اول توی <b>دو تا کانال اسپانسر</b> ما عضو شو.\\n\\n👇 <i>روی دکمه‌های زیر کلیک کن، بعدش دکمه ✅ تأیید رو بزن تا ربات برات باز بشه:</i>" if lang == 'fa' else tx.FORCE_JOIN[lang]
        await edit(cq.message, msg_text, kb_join(lang))
        return
"""
code = re.sub(r"    if FORCE_JOIN and not await is_member\(client, uid\):.*?return\n", force_join_new, code, flags=re.DOTALL)

# ۵. پیام خوش‌آمدگویی (بخش دستور /start)
start_new = """    if not await is_member(client, uid):
        msg_text = "👋 <b>سلام دوست من!</b>\\n\\n🔒 برای اینکه بتونی از امکانات ربات استفاده کنی، لطفا اول توی <b>دو تا کانال اسپانسر</b> ما عضو شو.\\n\\n👇 <i>روی دکمه‌های زیر کلیک کن، بعدش دکمه ✅ تأیید رو بزن تا ربات برات باز بشه:</i>" if lang == 'fa' else tx.FORCE_JOIN[lang]
        await message.reply_text(msg_text, reply_markup=kb_join(lang), parse_mode=enums.ParseMode.HTML)
        return\n"""
code = re.sub(r"    if not await is_member\(client, uid\):\n        await message\.reply_text\(tx\.FORCE_JOIN\[lang\].*?return\n", start_new, code, flags=re.DOTALL)


with open(bot_path, 'w', encoding='utf-8') as f:
    f.write(code)

print("✅ پچ نهایی قفل دوگانه کانال‌ها اعمال شد!")
