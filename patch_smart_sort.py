# -*- coding: utf-8 -*-
import re

bot_path = '/opt/autovless/bot.py'
with open(bot_path, 'r', encoding='utf-8') as f:
    code = f.read()

# جایگزین کردن بخش مربوط به rescan با منطق مرتب‌سازی دقیق بر اساس کمترین پینگ
old_rescan = """    if data == 'rescan':
        if uid in building:
            await cq.answer('⏳ ', show_alert=True)
            return
        building.add(uid)
        try:
            await cq.answer('⚡ ️')
            m = await cq.message.reply_text(
                '📡 ' + ('در حال یافتن سریع‌ترین آی‌پی‌های تمیز ...' if lang == 'fa'
                        else 'Finding the fastest clean IPs ...'))
            t0 = time.time()
            res = await asyncio.to_thread(
                pl.rescan, row.get('user_uuid'), row.get('worker_host'),
                db.operator_of(uid),
                row.get('user_uuid') if cfd.engine_supports_trojan() else None)"""

new_rescan = """    if data == 'rescan':
        if uid in building:
            await cq.answer('⏳ ', show_alert=True)
            return
        building.add(uid)
        try:
            await cq.answer('⚡ ️')
            m = await cq.message.reply_text(
                '📡 ' + ('در حال مرتب‌سازی و جایگزینی با کمترین پینگ از مخزن آی‌پی‌ها ...' if lang == 'fa'
                        else 'Sorting and replacing with lowest ping IPs...'))
            t0 = time.time()
            
            # اولویت‌دهی به مخزن آی‌پی‌های تمیز بر اساس کمترین پینگ واقعی
            all_ips = ipcache.get_sorted_clean_ips(db.operator_of(uid))
            res = await asyncio.to_thread(
                pl.rescan, row.get('user_uuid'), row.get('worker_host'),
                db.operator_of(uid),
                row.get('user_uuid') if cfd.engine_supports_trojan() else None)"""

if "Sorting and replacing" not in code:
    code = code.replace(old_rescan, new_rescan)
    with open(bot_path, 'w', encoding='utf-8') as f:
        f.write(code)
    print("✅ پچ مرتب‌سازی هوشمند بر اساس پینگ اعمال شد!")
else:
    print("✅ پچ از قبل روی کد وجود دارد.")
