# -*- coding: utf-8 -*-
bot_path = '/opt/autovless/bot.py'
with open(bot_path, 'r', encoding='utf-8') as f:
    code = f.read()

# تابع ایمن و ضدگلوله برای بررسی عضویت در دو کانال بدون ایجاد کرش یا ارور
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
            pass # اگر به کانال دسترسی نداشت یا ارور داد، گیر نکند
            
    # بررسی کانال دوم (@asrnovin_ir)
    if 'CHANNEL_ID_2' in globals() and CHANNEL_ID_2:
        try:
            m2 = await client.get_chat_member(CHANNEL_ID_2, uid)
            if m2.status not in (enums.ChatMemberStatus.MEMBER, enums.ChatMemberStatus.ADMINISTRATOR, enums.ChatMemberStatus.OWNER):
                return False
        except Exception:
            pass # جلوگیری از نمایش ارور ❌ به کاربر در صورت عدم دسترسی
            
    return True"""

# جایگزینی تابع قبلی با تابع جدید
import re
code = re.sub(r'async def is_member\(client, uid\):.*?(?=\ndef |\n@app|\Z)', new_is_member, code, flags=enums.ChatMemberStatus.MEMBER if hasattr(enums, 'ChatMemberStatus') else re.DOTALL)

with open(bot_path, 'w', encoding='utf-8') as f:
    f.write(code)

print("✅ پچ رفع ارور جوین اعمال شد!")
