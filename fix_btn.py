# -*- coding: utf-8 -*-
bot_path = '/opt/autovless/bot.py'
with open(bot_path, 'r', encoding='utf-8') as f:
    code = f.read()

target = "callback_data='build_warp')])\n"
replacement = "callback_data='build_warp')])\n    rows.append([InlineKeyboardButton('🔄 تبدیل لینک' if lang == 'fa' else '🔄 Convert Link', callback_data='convert_link')])\n"

if "convert_link" not in code and target in code:
    code = code.replace(target, replacement)
    with open(bot_path, 'w', encoding='utf-8') as f:
        f.write(code)
    print("دکمه با موفقیت اضافه شد!")
elif "convert_link" in code:
    print("دکمه از قبل در کد وجود دارد، فقط ربات را استارت کن.")
else:
    print("خطا در یافتن محل دکمه WARP.")
