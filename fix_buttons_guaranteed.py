# -*- coding: utf-8 -*-
bot_path = '/opt/autovless/bot.py'
with open(bot_path, 'r', encoding='utf-8') as f:
    lines = f.read().split('\n')

for i in range(len(lines)):
    # ۱: تزریق دکمه به منوی کانفیگ‌های تکی
    if "kb = InlineKeyboardMarkup([[InlineKeyboardButton(b['back'], callback_data='panel')]])" in lines[i]:
        lines[i] = lines[i].replace(
            "kb = InlineKeyboardMarkup([[InlineKeyboardButton(b['back'], callback_data='panel')]])",
            "kb = InlineKeyboardMarkup([[InlineKeyboardButton('🚀 افزایش سرعت و ضد فیلتر', callback_data='opt_speed')], [InlineKeyboardButton(b['back'], callback_data='panel')]])"
        )
    
    # ۲: تزریق دکمه به پایان پروسه بیلد (هنگام نمایش کانفیگ‌های جدید)
    elif "await client.send_message(uid, tx.sign('\\n'.join(tail))," in lines[i]:
        # این شرط برای این است که اگر قبلاً اضافه شده بود، دوباره اضافه نکند
        if i > 0 and "kb_opt" not in lines[i-1] and "opt_speed" not in lines[i-1]:
            lines[i] = "    kb_opt = InlineKeyboardMarkup([[InlineKeyboardButton('🚀 افزایش سرعت و ضد فیلتر', callback_data='opt_speed')]])\n" + lines[i].replace(
                "await client.send_message(uid, tx.sign('\\n'.join(tail)),",
                "await client.send_message(uid, tx.sign('\\n'.join(tail)), reply_markup=kb_opt,"
            )

with open(bot_path, 'w', encoding='utf-8') as f:
    f.write('\n'.join(lines))

print("✅ دکمه‌های اپتیمایز به صورت تضمینی به ربات تزریق شدند!")
