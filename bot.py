# -*- coding: utf-8 -*-
"""AutoVless v3 | Telegram panel bot (Pyrogram)."""
import asyncio
import io
import json
import time
import uuid as uuidlib
import qrcode
import re
from pyrogram import Client, enums, filters
from pyrogram.types import InlineKeyboardButton, InlineKeyboardMarkup

import autoheal
import cf_deploy as cfd
import db
import ipcache
import links as lk
import netutils as nu
import pages
import pipeline as pl
import proxyip as px
import texts as tx
import warp_gen
from config import (ADMINS, API_HASH, API_ID, BOT_TOKEN, BRAND, CHANNEL_ID,
                    CHANNEL_ID_2,
                    FORCE_JOIN, PUBLIC_BASE_URL, SUPPORT_ID, TARGET_PING_MS)
from texts import BTN

app = Client('autovless_v3', api_id=API_ID, api_hash=API_HASH, bot_token=BOT_TOKEN)
states = {}
building = set()
TOKEN_URL = ('https://dash.cloudflare.com/profile/api-tokens?permissionGroupKeys='
             '%5B%7B%22key%22%3A%22workers_scripts%22%2C%22type%22%3A%22edit%22%7D'
             '%2C%7B%22key%22%3A%22account_settings%22%2C%22type%22%3A%22read%22%7D'
             '%2C%7B%22key%22%3A%22zone%22%2C%22type%22%3A%22read%22%7D'
             '%2C%7B%22key%22%3A%22dns%22%2C%22type%22%3A%22edit%22%7D%5D'
             '&accountId=*&zoneId=all&name=AutoVless')

# ----------------------------------------------------------------- helpers
_snap_cache = {}
def snapshot():
    import time
    now = time.time()
    if 'data' in _snap_cache and now - _snap_cache.get('time', 0) < 30:
        return _snap_cache['data']
    data = {'cache': ipcache.stats(), 'pool': px.stats(), 'stats': db.counters()}
    _snap_cache['time'] = now
    _snap_cache['data'] = data
    return data
def L(uid): return db.lang_of(uid)
_member_cache = {}
async def is_member(client, uid):
    import time
    if not FORCE_JOIN: return True
    if uid in ADMINS: return True
    if uid in _member_cache and time.time() - _member_cache[uid] < 300:
        return True
    try:
        cid1 = CHANNEL_ID if str(CHANNEL_ID).startswith('@') or str(CHANNEL_ID).startswith('-100') else '@' + str(CHANNEL_ID)
        m1 = await client.get_chat_member(cid1, uid)
        if getattr(m1, 'status', None) in (enums.ChatMemberStatus.BANNED, enums.ChatMemberStatus.LEFT, enums.ChatMemberStatus.RESTRICTED):
            return False
    except Exception:
        return False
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
    _member_cache[uid] = time.time()
    return True

# ... unchanged bot handlers ...

# IMPORTANT: in the original full file, the only required fix is inside on_text:
# remove the nested `import re` under the admin-reply branch. The module-level
# `import re` above must be used by both the admin-reply and link-converter paths.
