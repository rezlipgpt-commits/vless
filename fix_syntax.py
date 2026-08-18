# -*- coding: utf-8 -*-
import re
import py_compile

with open('/opt/autovless/bot.py', 'r', encoding='utf-8') as f:
    code = f.read()

# ۱. ترمیم بریدگی پیام خوش‌آمدگویی و عضویت
p1 = re.compile(r'msg_text = "👋.*?" if lang == \'fa\' else tx\.FORCE_JOIN\[lang\]', re.DOTALL)
f1 = "msg_text = '👋 <b>سلام دوست من!</b>\\n\\n🔒 برای اینکه بتونی از امکانات ربات استفاده کنی، لطفا اول توی <b>دو تا کانال اسپانسر</b> ما عضو شو.\\n\\n👇 <i>روی دکمه‌های زیر کلیک کن، بعدش دکمه ✅ تأیید رو بزن تا ربات برات باز بشه:</i>' if lang == 'fa' else tx.FORCE_JOIN[lang]"
# استفاده از lambda برای جلوگیری از ترجمه مجدد \n
code = p1.sub(lambda m: f1, code)

# ۲. ترمیم بریدگی پیام هشدار (پاپ‌آپ)
p2 = re.compile(r"await cq\.answer\('⚠️ عزیز دل.*?, show_alert=True\)", re.DOTALL)
f2 = "await cq.answer('⚠️ عزیز دل، ربات متوجه شد هنوز توی هر دو کانال نیستی!\\n\\n👀 اول روی دکمه‌های بالا بزن و جوین شو، بعد برگرد اینجا تایید رو بزن.', show_alert=True)"
code = p2.sub(lambda m: f2, code)

with open('/opt/autovless/bot.py', 'w', encoding='utf-8') as f:
    f.write(code)

print("✅ متن‌های شکسته شده به هم دوخته شدند!")
