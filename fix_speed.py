# -*- coding: utf-8 -*-
import re

bot_path = '/opt/autovless/bot.py'
with open(bot_path, 'r', encoding='utf-8') as f:
    code = f.read()

# ۱. کش کردن تابع snapshot (جلوگیری از درگیری مداوم دیتابیس)
old_snap = "def snapshot(): return {'cache': ipcache.stats(), 'pool': px.stats(), 'stats': db.counters()}"
new_snap = """_snap_cache = {}
def snapshot():
    import time
    now = time.time()
    if 'data' in _snap_cache and now - _snap_cache.get('time', 0) < 30:
        return _snap_cache['data']
    data = {'cache': ipcache.stats(), 'pool': px.stats(), 'stats': db.counters()}
    _snap_cache['time'] = now
    _snap_cache['data'] = data
    return data"""

if '_snap_cache' not in code:
    code = code.replace(old_snap, new_snap)

# ۲. تزریق موتور کش هوشمند برای بررسی عضویت کانال‌ها
is_member_new = """_member_cache = {}
async def is_member(client, uid):
    import time
    if not FORCE_JOIN: return True
    if uid in ADMINS: return True
    
    # ⚡️ سیستم کش هوشمند: اگر کاربر تایید شده، تا ۵ دقیقه مزاحم سرور تلگرام نشو
    if uid in _member_cache and time.time() - _member_cache[uid] < 300:
        return True
        
    # تست کانال اول
    try:
        cid1 = CHANNEL_ID if str(CHANNEL_ID).startswith('@') or str(CHANNEL_ID).startswith('-100') else '@' + str(CHANNEL_ID)
        m1 = await client.get_chat_member(cid1, uid)
        if getattr(m1, 'status', None) in (enums.ChatMemberStatus.BANNED, enums.ChatMemberStatus.LEFT, enums.ChatMemberStatus.RESTRICTED):
            return False
    except Exception:
        return False
        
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
        return False
        
    # ثبت در کش برای سرعت موشکی در دفعات بعد
    _member_cache[uid] = time.time()
    return True
"""

code = re.sub(r'async def is_member\(client, uid\):.*?(?=\ndef |\n@app)', is_member_new, code, flags=re.DOTALL)

with open(bot_path, 'w', encoding='utf-8') as f:
    f.write(code)

print("✅ موتور توربو و کش هوشمند با موفقیت تزریق شد!")
