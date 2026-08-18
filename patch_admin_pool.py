# -*- coding: utf-8 -*-

bot_path = '/opt/autovless/bot.py'
with open(bot_path, 'r', encoding='utf-8') as f:
    code = f.read()

# ۱. جایگزینی دکمه‌های جدید در کیبوردهای شیشه‌ای داشبورد
old_kb_row = '[InlineKeyboardButton("♻️ پاکسازی", callback_data="adm_cleanup")]'
new_kb_row = '[InlineKeyboardButton("♻️ پاکسازی", callback_data="adm_cleanup"), InlineKeyboardButton("🌊 وضعیت استخر", callback_data="adm_pool")],\n        [InlineKeyboardButton("⚡️ جستجوی آی‌پی", callback_data="adm_refresh")]'

if "adm_pool" not in code:
    code = code.replace(old_kb_row, new_kb_row)

# ۲. تزریق منطق دکمه‌ها با فرمت خام (Raw String) برای جلوگیری قطعی از شکسته شدن خطوط
logic_inject = r"""        if data == 'adm_pool':
            try:
                rep = await asyncio.to_thread(px.report)
                cache = await asyncio.to_thread(ipcache.status)
                rows = ['🛠 <b>وضعیت زنده استخر آی‌پی</b>', tx.LINE,
                        f"⚡️ آی‌پی‌های تمیز: کل <b>{cache.get('total')}</b> · سالم <b>{cache.get('alive')}</b> · سریع <b>{cache.get('fast')}</b> · بهترین <b>{cache.get('best_ms')}ms</b>",
                        f"🔁 آخرین جستجو: تست <b>{cache.get('tested')}</b> | تایید <b>{cache.get('passed')}</b> | زمان <b>{cache.get('seconds')}s</b>",
                        f"🎯 رله فعال: <code>{rep.get('active') or '-'}</code>",
                        '', '<b>برترین رله‌ها:</b>']
                for r in rep.get('relays', [])[:5]:
                    rows.append(f"· <code>{r.get('host', '')}:{r.get('port', '')}</code> · {r.get('ms', '-')}ms" + (' ✅' if r.get('worker_ok') else ''))
                msg_text = '\n'.join(rows)
            except Exception as e:
                msg_text = f"❌ خطا در دریافت اطلاعات:\n<code>{e}</code>"
            await edit(cq.message, tx.sign(msg_text), InlineKeyboardMarkup([[InlineKeyboardButton("🔙 بازگشت به پنل", callback_data="adm_home")]]))
            return
        if data == 'adm_refresh':
            await edit(cq.message, '🔄 <b>در حال تازه‌سازی استخر و جستجوی آی‌پی‌های تمیز...</b>\n⏳ این عملیات ممکن است چند ثانیه طول بکشد.', None)
            try:
                await asyncio.to_thread(ipcache.cycle)
                await asyncio.to_thread(px.cycle)
                msg_text = '✅ <b>استخر با موفقیت تازه شد!</b>\nآی‌پی‌های جدید و سالم شناسایی و در مخزن ذخیره شدند.'
            except Exception as e:
                msg_text = f"❌ خطا در تازه‌سازی استخر:\n<code>{e}</code>"
            await edit(cq.message, tx.sign(msg_text), InlineKeyboardMarkup([[InlineKeyboardButton("🔙 بازگشت به پنل", callback_data="adm_home")]]))
            return
"""

# پیدا کردن لنگرگاه و چسباندن منطق جدید
anchor = "        if data == 'adm_cleanup':"
if "data == 'adm_pool'" not in code:
    code = code.replace(anchor, logic_inject + anchor)

with open(bot_path, 'w', encoding='utf-8') as f:
    f.write(code)

print("✅ دکمه‌های وضعیت استخر و جستجوی آی‌پی با موفقیت تزریق شدند!")
