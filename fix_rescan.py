# -*- coding: utf-8 -*-

bot_path = '/opt/autovless/bot.py'
with open(bot_path, 'r', encoding='utf-8') as f:
    code = f.read()

old_block = """            if not res['endpoints']:
                await edit(m, tx.sign('😕 ' + ('هیچ اندپوینت سالمی پیدا نشد. چند دقیقه بعد دوباره امتحان کن.' if lang == 'fa' else 'No healthy endpoint found.')), kb_panel(lang))
                return"""

new_block = """            if not res['endpoints']:
                await edit(m, tx.sign('🔄 <b>استخر آی‌پی خالی است! در حال اسکن عمیق شبکه...</b>\\n⏳ (این عملیات ممکن است ۲۰ تا ۳۰ ثانیه طول بکشد)' if lang == 'fa' else 'Refreshing IP pool...'), kb_panel(lang))
                await asyncio.to_thread(ipcache.cycle)
                res = await asyncio.to_thread(pl.rescan, row.get('user_uuid'), row.get('worker_host'), db.operator_of(uid), row.get('user_uuid') if cfd.engine_supports_trojan() else None)
                if not res.get('endpoints'):
                    await edit(m, tx.sign('❌ <b>متاسفانه ارتباط سرور با کلودفلر مسدود است!</b>\\n\\n💡 <b>راه‌حل قطعی:</b> برای دور زدن این مشکل، ربات را /start کنید و یک پنل جدید با <b>دامنه اختصاصی خودتان</b> بسازید (از workers.dev استفاده نکنید).' if lang == 'fa' else 'No healthy endpoint found.'), kb_panel(lang))
                    return"""

if "اسکن عمیق شبکه" not in code:
    code = code.replace(old_block, new_block)
    with open(bot_path, 'w', encoding='utf-8') as f:
        f.write(code)
    print("✅ پچ اسکن عمیق مجدد با موفقیت اعمال شد!")
else:
    print("✅ پچ از قبل اعمال شده است.")
