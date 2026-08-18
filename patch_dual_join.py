# -*- coding: utf-8 -*-
import re

# ۱. آپدیت config.py برای اضافه کردن کانال دوم
config_path = '/opt/autovless/config.py'
with open(config_path, 'r', encoding='utf-8') as f:
    cfg_code = f.read()

if 'CHANNEL_ID_2' not in cfg_code:
    cfg_code += "\n# کانال جوین اجباری دوم\nCHANNEL_ID_2 = '@asrnovin_ir'\n"
    with open(config_path, 'w', encoding='utf-8') as f:
        f.write(cfg_code)
    print("✅ کانال دوم به config.py اضافه شد.")

# ۲. آپدیت bot.py برای بررسی عضویت در هر دو کانال
bot_path = '/opt/autovless/bot.py'
with open(bot_path, 'r', encoding='utf-8') as f:
    bot_code = f.read()

# وارد کردن متغیر کانال دوم از config
if 'CHANNEL_ID_2' not in bot_code:
    bot_code = bot_code.replace("CHANNEL_ID,", "CHANNEL_ID,\n                    CHANNEL_ID_2,")

# بازنویسی تابع بررسی عضویت (is_member) برای چک کردن هر دو کانال
old_is_member = """async def is_member(client, uid):
    if not FORCE_JOIN or not CHANNEL_ID: return True
    if uid in ADMINS: return True
    try:
        m = await client.get_chat_member(CHANNEL_ID, uid)
        return m.status in (enums.ChatMemberStatus.MEMBER, enums.ChatMemberStatus.ADMINISTRATOR, enums.ChatMemberStatus.OWNER)
    except Exception: return False"""

new_is_member = """async def is_member(client, uid):
    if not FORCE_JOIN: return True
    if uid in ADMINS: return True
    
    # بررسی کانال اول
    if CHANNEL_ID:
        try:
            m1 = await client.get_chat_member(CHANNEL_ID, uid)
            if m1.status not in (enums.ChatMemberStatus.MEMBER, enums.ChatMemberStatus.ADMINISTRATOR, enums.ChatMemberStatus.OWNER):
                return False
        except Exception:
            return False
            
    # بررسی کانال دوم (@asrnovin_ir)
    if 'CHANNEL_ID_2' in globals() and CHANNEL_ID_2:
        try:
            m2 = await client.get_chat_member(CHANNEL_ID_2, uid)
            if m2.status not in (enums.ChatMemberStatus.MEMBER, enums.ChatMemberStatus.ADMINISTRATOR, enums.ChatMemberStatus.OWNER):
                return False
        except Exception:
            return False
            
    return True"""

if "CHANNEL_ID_2" not in bot_code or "m2 =" not in bot_code:
    bot_code = bot_code.replace(old_is_member, new_is_member)

# ۳. آپدیت کیبورد جوین برای نمایش هر دو کانال به کاربر
old_kb_join = """def kb_join(lang):
    b = BTN[lang]
    return InlineKeyboardMarkup([[InlineKeyboardButton(b['join'], url='https://t.me/' + CHANNEL_ID.lstrip('@'))], [InlineKeyboardButton(b['joined'], callback_data='check_join')]])"""

new_kb_join = """def kb_join(lang):
    b = BTN[lang]
    rows = [
        [InlineKeyboardButton("📢 جوین در کانال اول", url='https://t.me/' + CHANNEL_ID.lstrip('@'))],
        [InlineKeyboardButton("📢 جوین در کانال @asrnovin_ir", url='https://t.me/asrnovin_ir')],
        [InlineKeyboardButton(b['joined'], callback_data='check_join')]
    ]
    return InlineKeyboardMarkup(rows)"""

if "asrnovin_ir" not in bot_code:
    bot_code = bot_code.replace(old_kb_join, new_kb_join)

with open(bot_path, 'w', encoding='utf-8') as f:
    f.write(bot_code)

print("✅ پچ دوگانه‌ی جوین اجباری با موفقیت اعمال شد!")
