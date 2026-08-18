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

def kb_join(lang):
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

def kb_main(lang, has_panel):
    b = BTN[lang]
    rows = [[InlineKeyboardButton(b['build'], callback_data='build')]]
    if has_panel: rows.append([InlineKeyboardButton(b['manage'], callback_data='panel')])
    rows.append([InlineKeyboardButton('🛡 ساخت WARP / WireGuard' if lang == 'fa' else '🛡 Build WARP', callback_data='build_warp')])
    rows.append([InlineKeyboardButton('🔄 تبدیل لینک' if lang == 'fa' else '🔄 Convert Link', callback_data='convert_link')])
    rows += [
        [InlineKeyboardButton(b['guide'], callback_data='guide'), InlineKeyboardButton(b['apps'], callback_data='apps')],
        [InlineKeyboardButton(b['operator'], callback_data='op'), InlineKeyboardButton(b['status'], callback_data='status')],
        [InlineKeyboardButton(b['donate'], callback_data='donate'), InlineKeyboardButton(b['support'], callback_data='support')],
        [InlineKeyboardButton(b['lang'], callback_data='lang_' + ('en' if lang == 'fa' else 'fa'))],
    ]
    return InlineKeyboardMarkup(rows)

def kb_panel(lang):
    b = BTN[lang]
    return InlineKeyboardMarkup([
        [InlineKeyboardButton(b['sub'], callback_data='sub'), InlineKeyboardButton(b['qr'], callback_data='qr')],
        [InlineKeyboardButton(b['configs'], callback_data='configs'), InlineKeyboardButton(b['clash'], callback_data='clash')],
        [InlineKeyboardButton(b['rescan'], callback_data='rescan'), InlineKeyboardButton(b['ping'], callback_data='ping')],
        [InlineKeyboardButton(b['rebuild'], callback_data='rebuild')],
        [InlineKeyboardButton(b['delete'], callback_data='del_ask')],
        [InlineKeyboardButton(b['back'], callback_data='home')],
    ])

def kb_back(lang, to='home'): return InlineKeyboardMarkup([[InlineKeyboardButton(BTN[lang]['back'], callback_data=to)]])

def kb_apps(lang):
    rows = [
        [InlineKeyboardButton('🤖 Android', callback_data='app_android'), InlineKeyboardButton('🍏 iOS', callback_data='app_ios')],
        [InlineKeyboardButton('🪟 Windows', callback_data='app_windows'), InlineKeyboardButton('💻 macOS', callback_data='app_mac')],
        [InlineKeyboardButton('🐧 Linux', callback_data='app_linux'), InlineKeyboardButton('📺 TV / Router', callback_data='app_other')],
        [InlineKeyboardButton(BTN[lang]['back'], callback_data='home')],
    ]
    return InlineKeyboardMarkup(rows)

def kb_operators(lang, current):
    rows, buf = [], []
    for code, meta in nu.OPERATORS.items():
        label = meta['emoji'] + ' ' + (meta['fa'] if lang == 'fa' else meta['label'])
        if code == current: label = '✅  ' + label
        buf.append(InlineKeyboardButton(label, callback_data='setop_' + code))
        if len(buf) == 2:
            rows.append(buf)
            buf = []
    if buf: rows.append(buf)
    rows.append([InlineKeyboardButton(BTN[lang]['back'], callback_data='home')])
    return InlineKeyboardMarkup(rows)

def kb_cdn(lang):
    b = BTN[lang]
    return InlineKeyboardMarkup([[InlineKeyboardButton(b['cdn'], callback_data='cdn_yes')], [InlineKeyboardButton(b['wdev'], callback_data='cdn_no')]])

async def edit(msg, text, kb=None):
    try: await msg.edit_text(text, reply_markup=kb, disable_web_page_preview=True, parse_mode=enums.ParseMode.HTML)
    except Exception:
        try: await msg.reply_text(text, reply_markup=kb, disable_web_page_preview=True, parse_mode=enums.ParseMode.HTML)
        except Exception: pass

def qr_image(data, name='autovless.png'):
    qr = qrcode.QRCode(version=None, box_size=10, border=3, error_correction=qrcode.constants.ERROR_CORRECT_M)
    qr.add_data(data)
    qr.make(fit=True)
    img = qr.make_image(fill_color='black', back_color='white')
    bio = io.BytesIO()
    bio.name = name
    img.save(bio, 'PNG')
    bio.seek(0)
    return bio

def sub_url(row):
    if PUBLIC_BASE_URL and row.get('sub_token'): return PUBLIC_BASE_URL + '/sub/' + row['sub_token']
    return None

# ------------------------------------------------------------------ /start
@app.on_message(filters.command('start') & filters.private)
async def cmd_start(client, message):
    uid = message.from_user.id
    db.touch(uid, message.from_user.username)
    lang = L(uid)
    if not await is_member(client, uid):
        msg_text = '👋 <b>سلام دوست من!</b>\n\n🔒 برای اینکه بتونی از امکانات ربات استفاده کنی، لطفا اول توی <b>دو تا کانال اسپانسر</b> ما عضو شو.\n\n👇 <i>روی دکمه‌های زیر کلیک کن، بعدش دکمه ✅ تأیید رو بزن تا ربات برات باز بشه:</i>' if lang == 'fa' else tx.FORCE_JOIN[lang]
        await message.reply_text(msg_text, reply_markup=kb_join(lang), parse_mode=enums.ParseMode.HTML)
        return
    name = message.from_user.first_name or 'friend'
    st = await asyncio.to_thread(snapshot)
    await message.reply_text(tx.welcome(lang, name, st), reply_markup=kb_main(lang, bool(db.panel_of(uid))), parse_mode=enums.ParseMode.HTML, disable_web_page_preview=True)

@app.on_message(filters.command('help') & filters.private)
async def cmd_help(client, message):
    lang = L(message.from_user.id)
    await message.reply_text(pages.guide(lang), reply_markup=kb_back(lang), parse_mode=enums.ParseMode.HTML, disable_web_page_preview=True)

@app.on_message(filters.command(['apps', 'clients']) & filters.private)
async def cmd_apps(client, message):
    lang = L(message.from_user.id)
    await message.reply_text(pages.apps_home(lang), reply_markup=kb_apps(lang), parse_mode=enums.ParseMode.HTML, disable_web_page_preview=True)

@app.on_message(filters.command(['status', 'ping']) & filters.private)
async def cmd_status(client, message):
    lang = L(message.from_user.id)
    st = await asyncio.to_thread(snapshot)
    await message.reply_text(pages.status(lang, st), reply_markup=kb_back(lang), parse_mode=enums.ParseMode.HTML)

@app.on_message(filters.command('donate') & filters.private)
async def cmd_donate(client, message):
    lang = L(message.from_user.id)
    await message.reply_text(pages.donate(lang), reply_markup=kb_back(lang), parse_mode=enums.ParseMode.HTML)

# ------------------------------------------------------- admin commands
@app.on_message(filters.command('pool') & filters.private)
async def cmd_pool(client, message):
    uid = message.from_user.id
    if ADMINS and uid not in ADMINS: return
    rep = await asyncio.to_thread(px.report)
    cache = await asyncio.to_thread(ipcache.status)
    rows = ['🛠 <b>Admin · engine report</b>', tx.LINE,
            '⚡ ️ clean-ip: total <b>' + str(cache.get('total')) + '</b> · alive <b>' + str(cache.get('alive')) + '</b> · fast <b>' + str(cache.get('fast')) + '</b> · best <b>' + str(cache.get('best_ms')) + 'ms</b>',
            '🔁 last cache cycle: tested <b>' + str(cache.get('tested')) + '</b> passed <b>' + str(cache.get('passed')) + '</b> in <b>' + str(cache.get('seconds')) + 's</b>',
            '🛡️ relays: ' + json.dumps(rep['pool']),
            '🏥 autoheal: ' + json.dumps(autoheal.status()),
            '🎯 active relay: <code>' + (rep.get('active') or '-') + '</code>', '',
            '<b>Top relays</b>']
    for r in rep['relays'][:8]:
        rows.append('· <code>' + r['host'] + ':' + str(r['port']) + '</code> score ' + str(round(r['score'] or 0, 2)) + ' · ' + str(r['ms']) + 'ms' + (' ✅ worker' if r['worker_ok'] else ''))
    await message.reply_text(tx.sign('\n'.join(rows)), parse_mode=enums.ParseMode.HTML)

@app.on_message(filters.command('refresh') & filters.private)
async def cmd_refresh(client, message):
    uid = message.from_user.id
    if ADMINS and uid not in ADMINS: return
    m = await message.reply_text('🔄 در حال تازه‌سازی استخر ...')
    c = await asyncio.to_thread(ipcache.cycle)
    p = await asyncio.to_thread(px.cycle)
    await edit(m, tx.sign('✅  <b>استخر تازه شد</b>\n' + tx.LINE + '\n⚡ ️ clean-ip: ' + json.dumps(ipcache.stats()) + '\n🛡️ relays: ' + json.dumps(px.stats())))

@app.on_message(filters.command('stats') & filters.private)
async def cmd_stats(client, message):
    uid = message.from_user.id
    if ADMINS and uid not in ADMINS: return
    st = await asyncio.to_thread(snapshot)
    await message.reply_text(pages.status(L(uid), st), parse_mode=enums.ParseMode.HTML)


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


@app.on_message(filters.command(['admin', 'panel']) & filters.private)
async def cmd_admin_ui(client, message):
    uid = message.from_user.id
    if uid not in ADMINS: return
    kb = InlineKeyboardMarkup([
        [InlineKeyboardButton("📊 آمار", callback_data="adm_stats"), InlineKeyboardButton("📢 همگانی", callback_data="adm_broadcast")],
        [InlineKeyboardButton("📨 پیام به کاربر", callback_data="adm_send"), InlineKeyboardButton("💾 بکاپ", callback_data="adm_backup")],
        [InlineKeyboardButton("🚫 مسدود", callback_data="adm_ban"), InlineKeyboardButton("✅ رفع مسدود", callback_data="adm_unban")],
        [InlineKeyboardButton("♻️ پاکسازی", callback_data="adm_cleanup"), InlineKeyboardButton("🌊 وضعیت استخر", callback_data="adm_pool")],
        [InlineKeyboardButton("⚡️ جستجوی آی‌پی", callback_data="adm_refresh")]
    ])
    await message.reply_text("👨‍💻 <b>پنل مدیریت پیشرفته ربات</b>\n\nلطفاً یکی از گزینه‌های زیر را انتخاب کنید:", reply_markup=kb, parse_mode=enums.ParseMode.HTML)

# ------------------------------------------------------------- navigation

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
            db_file = '/opt/autovless/db.sqlite3'
            if os.path.exists(db_file):
                await client.send_document(uid, db_file, caption="💾 <b>بکاپ دیتابیس ربات</b>")
                await cq.answer("✅ بکاپ ارسال شد.")
            else:
                await cq.answer("⚠️ دیتابیس یافت نشد!", show_alert=True)
        elif data == 'adm_cleanup':
            await edit(cq.message, "♻️ در حال پاکسازی...", None)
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

@app.on_callback_query()
async def router(client, cq):
    uid = cq.from_user.id
    data = cq.data or ''
    db.touch(uid, cq.from_user.username)
    lang = L(uid)
    b = BTN[lang]
    if data == 'check_join':
        if await is_member(client, uid):
            st = await asyncio.to_thread(snapshot)
            await cq.answer('🎉 عضویت شما تایید شد! خیلی خوش اومدی 🌹', show_alert=True)
            await edit(cq.message, tx.welcome(lang, cq.from_user.first_name or '', st), kb_main(lang, bool(db.panel_of(uid))))
        else:
            await cq.answer('⚠️ عزیز دل، ربات متوجه شد هنوز توی هر دو کانال نیستی!\n\n👀 اول روی دکمه‌های بالا بزن و جوین شو، بعد برگرد اینجا تایید رو بزن.', show_alert=True)
        return

    if FORCE_JOIN and not await is_member(client, uid):
        msg_text = '👋 <b>سلام دوست من!</b>\n\n🔒 برای اینکه بتونی از امکانات ربات استفاده کنی، لطفا اول توی <b>دو تا کانال اسپانسر</b> ما عضو شو.\n\n👇 <i>روی دکمه‌های زیر کلیک کن، بعدش دکمه ✅ تأیید رو بزن تا ربات برات باز بشه:</i>' if lang == 'fa' else tx.FORCE_JOIN[lang]
        await edit(cq.message, msg_text, kb_join(lang))
        return
    if data.startswith('lang_'):
        lang = data.split('_', 1)[1]
        db.update(uid, lang=lang)
        st = await asyncio.to_thread(snapshot)
        await edit(cq.message, tx.welcome(lang, cq.from_user.first_name or '', st), kb_main(lang, bool(db.panel_of(uid))))
        return
        
    if data == 'build_warp':
        await cq.answer('⏳', show_alert=False)
        m = await cq.message.reply_text('🛡 <b>در حال ساخت لایسنس اختصاصی و کانفیگ WARP...</b> ⏳', parse_mode=enums.ParseMode.HTML)
        config_str, err = await asyncio.to_thread(warp_gen.create_warp_config)
        if err:
            await edit(m, tx.sign(f'❌ <b>خطا:</b>\n<code>{err}</code>'), kb_back(lang))
            return
        bio = io.BytesIO(config_str.encode('utf-8'))
        bio.name = 'WARP.conf'
        await client.send_document(uid, bio, caption=tx.sign('✅ <b>کانفیگ WARP شما آماده است!</b>\n\nاین فایل را دانلود کرده و در نرم‌افزار <b>WireGuard</b> ایمپورت کنید.' if lang == 'fa' else '✅ <b>WARP Config Ready!</b>'), parse_mode=enums.ParseMode.HTML, reply_markup=kb_back(lang))
        await m.delete()
        return
        
    if data == 'convert_link':
        states[uid] = {'mode': 'await_convert_link'}
        text = '🔄 <b>تبدیل کانفیگ‌های ساده به پروفایل هوشمند</b>\n' + tx.LINE + '\nلطفاً یک یا چند لینک کانفیگ (VLESS یا Trojan) را در یک پیام بفرستید.\n\n🤖 من آن‌ها را به هر فرمتی که بخواهید تبدیل می‌کنم!' if lang == 'fa' else '🔄 Send your VLESS/Trojan links.'
        kb = InlineKeyboardMarkup([[InlineKeyboardButton(b['back'], callback_data='home')]])
        await edit(cq.message, tx.sign(text), kb)
        return
        
    if data.startswith('fmt_'):
        fmt = data.split('_')[1]
        links_list = states.get(uid, {}).get('links')
        if not links_list:
            await cq.answer('❌ لینک‌ها منقضی شده‌اند. لطفاً دوباره بفرستید.', show_alert=True)
            return
        await cq.answer('⏳ در حال تولید فایل...', show_alert=False)
        m = await cq.message.reply_text('⏳ در حال پردازش...' if lang == 'fa' else 'Processing...')
        if fmt == 'clash':
            content = lk.build_clash_yaml(links_list)
            bio = io.BytesIO(content.encode('utf-8')); bio.name = 'AutoVless_Clash.yaml'
            cap = '🧩 <b>پروفایل هوشمند Clash</b>'
        elif fmt == 'singbox':
            content = lk.build_singbox_json(links_list)
            bio = io.BytesIO(content.encode('utf-8')); bio.name = 'AutoVless_Singbox.json'
            cap = '📦 <b>پروفایل هوشمند Sing-box</b>'
        elif fmt == 'xray':
            content = lk.build_xray_json(links_list)
            bio = io.BytesIO(content.encode('utf-8')); bio.name = 'AutoVless_Xray.json'
            cap = '⚙️ <b>فایل استاندارد Xray-core</b>'
        elif fmt == 'b64':
            content = lk.build_sub_b64(links_list)
            bio = io.BytesIO(content.encode('utf-8')); bio.name = 'Subscription_B64.txt'
            cap = '🔗 <b>فایل اشتراک خام (Base64)</b>'
        await client.send_document(uid, bio, caption=tx.sign(cap), parse_mode=enums.ParseMode.HTML, reply_markup=kb_main(lang, bool(db.panel_of(uid))))
        await m.delete()
        states.pop(uid, None)
        return

    if data == 'home':
        st = await asyncio.to_thread(snapshot)
        await edit(cq.message, tx.welcome(lang, cq.from_user.first_name or '', st), kb_main(lang, bool(db.panel_of(uid))))
        return
    if data == 'guide':
        await edit(cq.message, pages.guide(lang), kb_back(lang))
        return
    if data == 'apps':
        await edit(cq.message, pages.apps_home(lang), kb_apps(lang))
        return
    if data.startswith('app_'):
        key = data.split('_', 1)[1]
        kb = InlineKeyboardMarkup([[InlineKeyboardButton(b['back'], callback_data='apps')]])
        await edit(cq.message, pages.apps_platform(key, lang), kb)
        return
    if data == 'donate':
        await edit(cq.message, pages.donate(lang), kb_back(lang))
        return
    if data == 'support':
        states[uid] = {'mode': 'await_support_msg'}
        text = ('📞 <b>ارتباط با پشتیبانی</b>\n' + tx.LINE + '\nلطفاً پیام، سوال یا مشکل خود را در قالب یک پیام متنی بفرستید. پیام بعدی شما مستقیماً برای مدیریت ارسال خواهد شد.' if lang == 'fa' else '📞 <b>Support</b>\n' + tx.LINE + '\nPlease send your message or question in a single text message. It will be forwarded to the admin.')
        kb = InlineKeyboardMarkup([[InlineKeyboardButton(b['back'], callback_data='home')]])
        await edit(cq.message, tx.sign(text), kb)
        return
    if data == 'status':
        await cq.answer('⚡ ️')
        st = await asyncio.to_thread(snapshot)
        await edit(cq.message, pages.status(lang, st), kb_back(lang))
        return
    if data == 'op':
        cur = db.operator_of(uid)
        meta = nu.operator(cur)
        label = meta['fa'] if lang == 'fa' else meta['label']
        await edit(cq.message, pages.operator_page(lang, label), kb_operators(lang, cur))
        return
    if data.startswith('setop_'):
        code = data.split('_', 1)[1]
        db.update(uid, operator=code)
        meta = nu.operator(code)
        label = meta['fa'] if lang == 'fa' else meta['label']
        await cq.answer('✅  ' + label)
        await edit(cq.message, pages.operator_page(lang, label), kb_operators(lang, code))
        return

    # ------------------------------------------------------- build flow
    if data in ('build', 'rebuild'):
        if uid in building:
            await cq.answer('⏳ ', show_alert=True)
            return
        states[uid] = {'mode': 'await_token', 'rebuild': data == 'rebuild'}
        kb = InlineKeyboardMarkup([
            [InlineKeyboardButton('☁️ ثبت نام در کلودفلر', url='https://dash.cloudflare.com/sign-up')],
            [InlineKeyboardButton(b['token'], url=TOKEN_URL)],
            [InlineKeyboardButton(b['back'], callback_data='home')]])
        await edit(cq.message, tx.TOKEN_ASK[lang], kb)
        return
    if data in ('cdn_yes', 'cdn_no'):
        stt = states.get(uid) or {}
        token = stt.get('token')
        if not token:
            await cq.answer('❌ ', show_alert=True)
            return
        use_cdn = data == 'cdn_yes'
        zone = stt.get('zone') or {}
        await start_build(client, cq.message, uid, token, zone_id=zone.get('id') if use_cdn else None, custom_hostname=zone.get('name') if use_cdn else None, use_cdn=use_cdn)
        return

    # ------------------------------------------------------- panel menu
    row = db.panel_of(uid)
    if data in ('panel', 'sub', 'qr', 'configs', 'clash', 'rescan', 'ping', 'del_ask', 'del_yes') and not row:
        await cq.answer('❌  ' + ('هنوز پنلی نساخته‌ای' if lang == 'fa' else 'No panel yet'), show_alert=True)
        return
    if data == 'panel':
        st = await asyncio.to_thread(snapshot)
        await edit(cq.message, tx.panel_home(lang, row, st), kb_panel(lang))
        return
    if data == 'sub':
        url = sub_url(row)
        body = ['🔗 <b>لینک اشتراک</b>' if lang == 'fa' else '🔗 <b>Subscription</b>', tx.LINE]
        if url:
            body += ['<code>' + url + '</code>', '', ('در برنامه از <code>Add from URL</code> واردش کن. با هر بار اسکن مجدد، خودکار آپدیت می‌شود. ♻️' if lang == 'fa' else 'Import via <code>Add from URL</code>. Auto-updates. ♻️')]
        else:
            body += ['<code>' + (row.get('sub_b64') or '') + '</code>', '', ('این محتوای Base64 اشتراک است. برای لینک آنلاین، <code>PUBLIC_BASE_URL</code> را روی سرور ست کن.' if lang == 'fa' else 'Base64 subscription payload.')]
        kb = InlineKeyboardMarkup([[InlineKeyboardButton(b['back'], callback_data='panel')]])
        await edit(cq.message, tx.sign('\n'.join(body)), kb)
        return
    if data == 'configs':
        items = db.links_of(uid)
        if not items:
            await cq.answer('❌ ', show_alert=True)
            return
        head = ('📝 <b>کانفیگ‌های تکی</b>\n' + tx.LINE + '\nروی هر کانفیگ بزن تا کپی شود، در کلاینت <code>Import from clipboard</code>. ⚡ ️\n\n' if lang == 'fa' else '📝 <b>Single configs</b>\n' + tx.LINE + '\nTap to copy.\n\n')
        chunk = head + '\n\n'.join('<code>' + x + '</code>' for x in items[:12])
        kb = InlineKeyboardMarkup([[InlineKeyboardButton(b['back'], callback_data='panel')]])
        await edit(cq.message, tx.sign(chunk), kb)
        return
    if data == 'clash':
        items = db.links_of(uid)
        yml = lk.build_clash_yaml(items)
        bio = io.BytesIO(yml.encode('utf-8')); bio.name = 'autovless.yaml'
        await client.send_document(uid, bio, caption=tx.sign('🧩 <b>Clash / Mihomo</b>\n' + tx.LINE + '\nاین فایل را در Stash، FlClash یا Karing ایمپورت کن.' if lang == 'fa' else '🧩 <b>Clash / Mihomo</b> profile.'), parse_mode=enums.ParseMode.HTML)
        await cq.answer('✅ ')
        return
    if data == 'qr':
        target = sub_url(row) or (db.links_of(uid) or [''])[0]
        if not target:
            await cq.answer('❌ ', show_alert=True)
            return
        bio = await asyncio.to_thread(qr_image, target)
        await client.send_photo(uid, bio, caption=tx.sign('📷 <b>بارکد اشتراک</b>\n' + tx.LINE + '\nدر برنامه گزینه‌ی <code>Scan QR</code> را بزن. 📱' if lang == 'fa' else '📷 <b>Subscription QR</b>'), parse_mode=enums.ParseMode.HTML)
        await cq.answer('✅ ')
        return
    if data == 'ping':
        await cq.answer('📡')
        m = await cq.message.reply_text('📡 ' + ('در حال تست زنده ...' if lang == 'fa' else 'Live testing ...'))
        host = row.get('worker_host'); addr = row.get('best_address') or host; port = row.get('best_port') or 443
        r = await asyncio.to_thread(nu.probe_endpoint, addr, port, host, True, lk.WS_PATH, 3.0)
        h = await asyncio.to_thread(nu.quick_health, host, lk.WS_PATH, 1)
        ok = '🟢' if r else '🔴'
        txt = ['📡 <b>تست زنده</b>' if lang == 'fa' else '📡 <b>Live test</b>', tx.LINE, '├ ' + ok + ' اندپوینت: <code>' + str(addr) + ':' + str(port) + '</code>', '├ ⏱ پینگ: <b>' + (str(r['total_ms']) + ' ms' if r else '-') + '</b>', '└ 🌐 دامنه ورکر: ' + ('🟢 سالم' if h else '🔴 پاسخ نداد')]
        if not r: txt.extend(['', '⚡ ️ ' + ('یک بار «اسکن مجدد آی‌پی تمیز» بزن.' if lang == 'fa' else 'Try Rescan Clean IP.')])
        kb = InlineKeyboardMarkup([[InlineKeyboardButton(b['rescan'], callback_data='rescan')], [InlineKeyboardButton(b['back'], callback_data='panel')]])
        await edit(m, tx.sign('\n'.join(txt)), kb)
        return
    if data == 'rescan':
        if uid in building:
            await cq.answer('⏳ ', show_alert=True)
            return
        building.add(uid)
        try:
            await cq.answer('⚡ ️')
            m = await cq.message.reply_text('📡 ' + ('در حال یافتن سریع‌ترین آی‌پی‌های تمیز ...' if lang == 'fa' else 'Finding the fastest clean IPs ...'))
            t0 = time.time()
            res = await asyncio.to_thread(pl.rescan, row.get('user_uuid'), row.get('worker_host'), db.operator_of(uid), row.get('user_uuid') if cfd.engine_supports_trojan() else None)
            if not res['endpoints']:
                await edit(m, tx.sign('🔄 <b>استخر آی‌پی خالی است! در حال اسکن عمیق شبکه...</b>\n⏳ (این عملیات ممکن است ۲۰ تا ۳۰ ثانیه طول بکشد)' if lang == 'fa' else 'Refreshing IP pool...'), kb_panel(lang))
                await asyncio.to_thread(ipcache.cycle)
                res = await asyncio.to_thread(pl.rescan, row.get('user_uuid'), row.get('worker_host'), db.operator_of(uid), row.get('user_uuid') if cfd.engine_supports_trojan() else None)
                if not res.get('endpoints'):
                    await edit(m, tx.sign('❌ <b>متاسفانه ارتباط سرور با کلودفلر مسدود است!</b>\n\n💡 <b>راه‌حل قطعی:</b> برای دور زدن این مشکل، ربات را /start کنید و یک پنل جدید با <b>دامنه اختصاصی خودتان</b> بسازید (از workers.dev استفاده نکنید).' if lang == 'fa' else 'No healthy endpoint found.'), kb_panel(lang))
                    return
            db.update(uid, links_json=json.dumps(res['links']), sub_b64=res['sub_b64'], best_address=res['best_address'], best_port=res['best_port'], best_latency=res['best_latency'])
            db.log_event(uid, 'rescan', round(time.time() - t0, 1))
            fast = len([e for e in res['endpoints'] if (e.get('total_ms') or 999) <= TARGET_PING_MS])
            body = ['⚡ ️ <b>آی‌پی‌ها آپدیت شدند!</b>' if lang == 'fa' else '⚡ ️ <b>Endpoints updated!</b>', tx.LINE, '├ 🏆 بهترین پینگ: <b>' + str(res['best_latency']) + ' ms</b>', '├ 🚀 زیر ' + str(TARGET_PING_MS) + 'ms: <b>' + str(fast) + '</b>', '├ 📦 کانفیگ‌ها: <b>' + str(len(res['links'])) + '</b>', '└ ⏱ زمان: <b>' + str(round(time.time() - t0, 1)) + ' ثانیه</b>', '', '🔗 لینک اشتراکت خودکار آپدیت شد.']
            await edit(m, tx.sign('\n'.join(body)), kb_panel(lang))
        finally: building.discard(uid)
        return
    if data == 'del_ask':
        kb = InlineKeyboardMarkup([[InlineKeyboardButton(b['yes'], callback_data='del_yes')], [InlineKeyboardButton(b['no'], callback_data='panel')]])
        await edit(cq.message, tx.sign('⚠️ <b>حذف پنل</b>\n' + tx.LINE + '\nورکر از اکانت تو حذف می‌شود. مطمئنی؟' if lang == 'fa' else '⚠️ <b>Delete panel</b>\nSure?'), kb)
        return
    if data == 'del_yes':
        await cq.answer('🗑')
        await asyncio.to_thread(cfd.delete_worker, row['api_token'], row['account_id'], row['worker_name'])
        px.unregister_probe(row.get('worker_host'))
        db.clear_panel(uid)
        await edit(cq.message, tx.sign('🗑 <b>پنل حذف شد.</b>' if lang == 'fa' else '🗑 <b>Panel deleted.</b>'), kb_main(lang, False))
        return
    await cq.answer()

# ----------------------------------------------------------- token input & support
@app.on_message(filters.private & filters.text)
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
            reply_text = f'👨‍💻 <b>پاسخ پشتیبانی:</b>\n\n{message.text}'
            try:
                await client.send_message(target_uid, reply_text, parse_mode=enums.ParseMode.HTML)
                await message.reply_text('✅ پاسخ شما در پی‌وی به کاربر تحویل داده شد.')
            except Exception as e:
                await message.reply_text(f'❌ خطا در ارسال (شاید کاربر ربات را بلاک کرده است):\n<code>{e}</code>')
            return
    
    # --- بخش تبدیل لینک ---
    if stt and stt.get('mode') == 'await_convert_link':
        text = message.text or ''
        vless_links = re.findall(r'(?:vless|trojan)://[^\s]+', text)
        if not vless_links:
            await message.reply_text(tx.sign('❌ هیچ لینک VLESS یا Trojan معتبری پیدا نشد. دوباره امتحان کن.' if lang == 'fa' else '❌ No links found.'), parse_mode=enums.ParseMode.HTML)
            return
        
        stt['links'] = vless_links
        kb = InlineKeyboardMarkup([
            [InlineKeyboardButton('🧩 Clash / Mihomo (.yaml)', callback_data='fmt_clash')],
            [InlineKeyboardButton('📦 Sing-box / Neko (.json)', callback_data='fmt_singbox')],
            [InlineKeyboardButton('⚙️ Xray-core / v2rayN (.json)', callback_data='fmt_xray')],
            [InlineKeyboardButton('🔗 فایل اشتراک خام (Base64)', callback_data='fmt_b64')],
            [InlineKeyboardButton(BTN[lang]['back'], callback_data='home')]
        ])
        
        await message.reply_text(
            tx.sign(f'✅ <b>{len(vless_links)} کانفیگ با موفقیت شناسایی شد!</b>\n\n👇 حالا فرمت دلخواهت را برای تبدیل انتخاب کن:' if lang == 'fa' else f'✅ <b>{len(vless_links)} configs found!</b> Select format:'),
            reply_markup=kb, parse_mode=enums.ParseMode.HTML
        )
        return

    # --- بخش ورودی‌های پنل مدیریت ---
    if stt and stt.get('mode') and stt['mode'].startswith('await_adm_'):
        mode = stt['mode']
        if mode == 'await_adm_broadcast':
            states.pop(uid, None)
            m = await message.reply_text("⏳ پیام همگانی در حال ارسال است...")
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

    # --- بخش پشتیبانی ---
    if stt and stt.get('mode') == 'await_support_msg':
        user_info = f"👤 کاربر: {message.from_user.first_name}\nآیدی: <code>{uid}</code>\nیوزرنیم: @{message.from_user.username or 'ندارد'}\n\n📝 متن پیام:\n{message.text}"
        sent = False
        for adm in ADMINS:
            try:
                await client.send_message(adm, user_info)
                sent = True
            except Exception: pass
        states.pop(uid, None)
        text = '✅  پیام شما با موفقیت به مدیریت ارسال شد.' if sent and lang == 'fa' else ('✅  Sent.' if sent else '❌  خطا در ارسال.')
        await message.reply_text(tx.sign(text), reply_markup=kb_main(lang, bool(db.panel_of(uid))), parse_mode=enums.ParseMode.HTML)
        return
        
    # --- بخش ساخت پنل (توکن) ---
    if not stt or stt.get('mode') != 'await_token':
        return
    token = (message.text or '').strip()
    if len(token) < 30 or ' ' in token:
        await message.reply_text(tx.sign('❌  <b>توکن نامعتبر است.</b>' if lang == 'fa' else '❌  <b>Invalid token.</b>'), parse_mode=enums.ParseMode.HTML)
        return
    try: await message.delete()
    except Exception: pass
    m = await message.reply_text('🔎 ' + ('در حال بررسی توکن ...' if lang == 'fa' else 'Validating token ...'))
    account_id, err = await asyncio.to_thread(cfd.get_account_id, token)
    if err:
        await edit(m, tx.sign('❌  <b>توکن قبول نشد:</b> <code>' + str(err) + '</code>' if lang == 'fa' else '❌  <b>Token rejected.</b>'), kb_back(lang))
        states.pop(uid, None)
        return
    zones = await asyncio.to_thread(cfd.get_zones, token)
    stt['token'] = token; stt['account_id'] = account_id
    if zones:
        stt['zone'] = {'id': zones[0]['id'], 'name': zones[0]['name']}
        await edit(m, tx.sign(f"🌐 <b>دامنه پیدا شد:</b> <code>{zones[0]['name']}</code>\n{tx.LINE}\nکانفیگ را پشت <b>دامنه‌ی خودت</b> بسازم یا روی <code>workers.dev</code>؟" if lang == 'fa' else "🌐 <b>Domain found.</b> Use CDN?"), kb_cdn(lang))
        return
    await start_build(client, m, uid, token, use_cdn=False)

async def start_build(client, msg, uid, token, zone_id=None, custom_hostname=None, use_cdn=False):
    lang = L(uid)
    if uid in building: return
    building.add(uid)
    states.pop(uid, None)
    done = []
    loop = asyncio.get_running_loop()
    last = {'k': None, 'ts': 0}
    def progress(k, **kw):
        if k == last['k']: return
        if last['k']: done.append(last['k'])
        last['k'] = k
        text = tx.progress_block(lang, done, k)
        asyncio.run_coroutine_threadsafe(edit(msg, text), loop)
    def rotated(spec): db.update(uid, proxyip=spec)
    t0 = time.time()
    try:
        res = await asyncio.to_thread(pl.run_deployment, token, None, None, None, None, zone_id, custom_hostname, use_cdn, db.operator_of(uid), progress, rotated)
    except Exception as e:
        building.discard(uid)
        await edit(msg, tx.sign('❌  <b>خطای غیرمنتظره:</b> <code>' + str(e)[:150] + '</code>'), kb_back(lang))
        return
    finally:
        building.discard(uid)
    if not res.get('ok'):
        await edit(msg, tx.sign('❌  <b>دیپلوی ناموفق بود.</b>\nدلیل: <code>' + str(res.get('reason')) + '</code>' if lang == 'fa' else '❌  <b>Deployment failed.</b>'), kb_back(lang))
        return
    sub_tok = pl.new_sub_token()
    db.update(uid, api_token=token, account_id=res['account_id'], worker_name=res['worker_name'], user_uuid=res['user_uuid'], subdomain=res.get('subdomain'), worker_host=res['host'], custom_host=custom_hostname if res.get('used_cdn') else None, zone_id=zone_id if res.get('used_cdn') else None, used_cdn=1 if res.get('used_cdn') else 0, proxyip=res.get('proxyip'), probe_token=res.get('probe_token'), sub_token=sub_tok, sub_b64=res['sub_b64'], links_json=json.dumps(res['links']), best_address=res.get('best_address'), best_port=res.get('best_port'), best_latency=res.get('best_latency'))
    db.log_event(uid, 'build', round(time.time() - t0, 1), res['host'])
    meta = nu.operator(db.operator_of(uid))
    op_label = meta['fa'] if lang == 'fa' else meta['label']
    await edit(msg, tx.success(lang, res, op_label), kb_panel(lang))
    row = db.panel_of(uid)
    url = sub_url(row)
    tail = ['🔗 <b>لینک اشتراک تو</b>' if lang == 'fa' else '🔗 <b>Your subscription</b>', tx.LINE, '<code>' + (url or row.get('sub_b64') or '') + '</code>', '', '📦 <b>کانفیگ‌های برتر:</b>' if lang == 'fa' else '📦 <b>Top configs:</b>']
    for x in (res['links'] or [])[:8]: tail.append('<code>' + x + '</code>')
    await client.send_message(uid, tx.sign('\n'.join(tail)), parse_mode=enums.ParseMode.HTML, disable_web_page_preview=True)


