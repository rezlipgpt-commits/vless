# -*- coding: utf-8 -*-
import os

path = '/opt/autovless/bot.py'
with open(path, 'r', encoding='utf-8') as f:
    code = f.read()

# ۱. اضافه کردن موتور WARP به ایمپورت‌های فایل
if 'import warp_gen' not in code:
    code = code.replace('import texts as tx\n', 'import texts as tx\nimport warp_gen\n')

# ۲. تزریق دکمه‌ی جدید به منوی اصلی
old_btn = "    rows += [\n"
new_btn = "    rows.append([InlineKeyboardButton('🛡 ساخت WARP / WireGuard' if lang == 'fa' else '🛡 Build WARP', callback_data='build_warp')])\n    rows += [\n"
if "callback_data='build_warp'" not in code:
    code = code.replace(old_btn, new_btn)

# ۳. تزریق منطقِ ساخت کانفیگ و ارسال فایل به کاربر
old_router = "    if data == 'home':"
new_router = """    if data == 'build_warp':
        await cq.answer('⏳', show_alert=False)
        m = await cq.message.reply_text('🛡 <b>در حال ساخت لایسنس اختصاصی و کانفیگ WARP...</b> ⏳', parse_mode=enums.ParseMode.HTML)
        config_str, err = await asyncio.to_thread(warp_gen.create_warp_config)
        if err:
            await edit(m, tx.sign(f'❌ <b>خطا:</b>\\n<code>{err}</code>'), kb_back(lang))
            return
        
        import io
        bio = io.BytesIO(config_str.encode('utf-8'))
        bio.name = 'WARP.conf'
        await client.send_document(
            uid, bio, 
            caption=tx.sign('✅ <b>کانفیگ WARP / WireGuard شما آماده است!</b>\\n\\nاین فایل را دانلود کرده و در نرم‌افزار <b>WireGuard</b> ایمپورت کنید.' if lang == 'fa' else '✅ <b>WARP Config Ready!</b>\\nImport to WireGuard app.'),
            parse_mode=enums.ParseMode.HTML,
            reply_markup=kb_back(lang)
        )
        await m.delete()
        return
    if data == 'home':"""

if "data == 'build_warp'" not in code:
    code = code.replace(old_router, new_router)

with open(path, 'w', encoding='utf-8') as f:
    f.write(code)

print("Patch applied successfully!")
