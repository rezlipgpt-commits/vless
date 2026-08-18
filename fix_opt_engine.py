# -*- coding: utf-8 -*-
bot_path = '/opt/autovless/bot.py'
with open(bot_path, 'r', encoding='utf-8') as f:
    lines = f.read().split('\n')

# پیدا کردن محل دقیق تزریق در داخل تابع router
inject_idx = -1
for i, line in enumerate(lines):
    if "if data == 'check_join':" in line:
        inject_idx = i
        break

# کدهای موتور اپتیمایز با فاصله‌گذاری دقیق پایتون
opt_logic = [
    "    if data == 'opt_speed':",
    "        text = cq.message.text or cq.message.caption",
    "        if not text:",
    "            await cq.answer('خطا: متن کانفیگ پیدا نشد!', show_alert=True)",
    "            return",
    "        import re",
    "        configs = re.findall(r'vless://\\S+', text)",
    "        if not configs:",
    "            await cq.answer('هیچ کانفیگ VLESS ای یافت نشد!', show_alert=True)",
    "            return",
    "        await cq.answer('⏳ در حال اپتیمایز و خرد کردن پکت‌ها...', show_alert=False)",
    "        cs_params = 'cs=TLS_AES_256_GCM_SHA384%3ATLS_CHACHA20_POLY1305_SHA256%3ATLS_AES_128_GCM_SHA256&fp=unsafe'",
    "        fragment_params = 'fm=%7B%22tcp%22%3A%5B%7B%22type%22%3A%22fragment%22%2C%22settings%22%3A%7B%22packets%22%3A%22tlshello%22%2C%22lengths%22%3A%5B%225%22%2C%2294%22%2C%221%22%5D%2C%22delays%22%3A%5B%220%22%5D%2C%22maxSplit%22%3A%220%22%7D%7D%2C%7B%22type%22%3A%22fragment%22%2C%22settings%22%3A%7B%22packets%22%3A%221-1%22%2C%22lengths%22%3A%5B%22109%22%2C%221%22%5D%2C%22delays%22%3A%5B%221%22%5D%2C%22maxSplit%22%3A%22355%22%7D%7D%5D%7D'",
    "        opt_text = '🚀 <b>کانفیگ‌های توربو و بهینه‌شده شما:</b>\\n\\n'",
    "        for conf in configs:",
    "            if '?' in conf:",
    "                opt_conf = conf.replace('?', f'?{cs_params}&{fragment_params}&')",
    "            else:",
    "                opt_conf = conf",
    "            opt_text += f'<code>{opt_conf}</code>\\n\\n'",
    "        opt_text += '✅ <i>سرعت دانلود و آپلود این کانفیگ‌ها به حداکثر رسیده است.</i>\\n⚠️ <b>توجه:</b> لطفاً برای اتصال از برنامه‌های NekoBox یا نسخه‌های جدید v2rayNG استفاده کنید.'",
    "        try:",
    "            await cq.message.edit_reply_markup(reply_markup=None)",
    "        except:",
    "            pass",
    "        await cq.message.reply_text(opt_text, quote=True, parse_mode=enums.ParseMode.HTML)",
    "        return",
    ""
]

# بررسی اینکه آیا قبلاً این کد اضافه شده یا نه
already_injected = any("data == 'opt_speed'" in line for line in lines)

if not already_injected and inject_idx != -1:
    # تزریق کدها دقیقاً در خط مناسب
    for i, logic_line in enumerate(opt_logic):
        lines.insert(inject_idx + i, logic_line)
    
    with open(bot_path, 'w', encoding='utf-8') as f:
        f.write('\n'.join(lines))
    print("✅ موتور اپتیمایز با موفقیت به قلب تابع router متصل شد!")
elif already_injected:
    print("✅ کد از قبل در مسیر درست قرار دارد.")
else:
    print("❌ محل تزریق پیدا نشد.")
