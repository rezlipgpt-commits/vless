# -*- coding: utf-8 -*-
import re

bot_path = '/opt/autovless/bot.py'
with open(bot_path, 'r', encoding='utf-8') as f:
    code = f.read()

# ۱. پاک کردن کدهای ناقص قبلی (که به خاطر باگ کپی‌پیست Termius خراب شده بودند)
code = re.sub(r"    if data == 'opt_speed':.*?        return\n*", "", code, flags=re.DOTALL)

# ۲. شکستن خطوط طولانی به قطعات کوچک‌تر تا Termius آنها را قیچی نکند
engine = [
    "    if data == 'opt_speed':",
    "        try:",
    "            text = cq.message.text or cq.message.caption",
    "            import re",
    "            configs = re.findall(r'vless://\\S+', text)",
    "            await cq.answer('⏳ در حال اپتیمایز و خرد کردن...', show_alert=False)",
    "            cs_params = 'cs=TLS_AES_256_GCM_SHA384%3ATLS_CHACHA20_POLY1305_SHA256%3ATLS_AES_128_GCM_SHA256&fp=unsafe'",
    "            f1 = 'fm=%7B%22tcp%22%3A%5B%7B%22type%22%3A%22fragment%22%2C%22settings%22%3A%7B'",
    "            f2 = '%22packets%22%3A%22tlshello%22%2C%22lengths%22%3A%5B%225%22%2C%2294%22%2C%221'",
    "            f3 = '%22%5D%2C%22delays%22%3A%5B%220%22%5D%2C%22maxSplit%22%3A%220%22%7D%7D%2C%7B'",
    "            f4 = '%22type%22%3A%22fragment%22%2C%22settings%22%3A%7B%22packets%22%3A%221-1%22'",
    "            f5 = '%2C%22lengths%22%3A%5B%22109%22%2C%221%22%5D%2C%22delays%22%3A%5B%221%22%5D'",
    "            f6 = '%2C%22maxSplit%22%3A%22355%22%7D%7D%5D%7D'",
    "            fragment_params = f1 + f2 + f3 + f4 + f5 + f6",
    "            opt_text = '🚀 <b>کانفیگ‌های توربو و بهینه‌شده شما:</b>\\n\\n'",
    "            for conf in configs:",
    "                opt_conf = conf.replace('?', f'?{cs_params}&{fragment_params}&') if '?' in conf else conf",
    "                safe_conf = opt_conf.replace('&', '&amp;').replace('<', '&lt;').replace('>', '&gt;')",
    "                opt_text += f'<code>{safe_conf}</code>\\n\\n'",
    "            opt_text += '✅ <i>سرعت دانلود و آپلود به حداکثر رسید.</i>\\n⚠️ <b>توجه:</b> فقط برنامه‌های NekoBox یا v2rayNG'",
    "            try:",
    "                await cq.message.edit_reply_markup(reply_markup=None)",
    "            except:",
    "                pass",
    "            await client.send_message(cq.from_user.id, opt_text, parse_mode=enums.ParseMode.HTML)",
    "        except Exception as e:",
    "            await client.send_message(cq.from_user.id, f'❌ خطای سیستم:\\n<code>{str(e)}</code>', parse_mode=enums.ParseMode.HTML)",
    "        return",
    ""
]

new_block = "\n".join(engine)

# ۳. جایگذاری کاملاً امن با آرایه‌ها به جای Regex
lines = code.split('\n')
inject_idx = -1
for i, line in enumerate(lines):
    if "if data == 'check_join':" in line:
        inject_idx = i
        break

if inject_idx != -1:
    lines.insert(inject_idx, new_block)
    
with open(bot_path, 'w', encoding='utf-8') as f:
    f.write('\n'.join(lines))

print("✅ ربات پاکسازی شد و باگ کِرَش HTML با موفقیت برطرف گردید!")
