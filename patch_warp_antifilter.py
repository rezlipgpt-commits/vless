# -*- coding: utf-8 -*-
import re
import random

bot_path = '/opt/autovless/bot.py'
with open(bot_path, 'r', encoding='utf-8') as f:
    code = f.read()

# منطق تولید کانفیگ ضد‌فیلتر (تولید reserved تصادفی برای دور زدن DPI)
antifilter_logic = r"""
    # ⚡️ موتور هوشمند ساخت کانفیگ ضد‌فیلتر (Sing-box Compatible)
    reserved = [random.randint(1, 255), random.randint(1, 255), random.randint(1, 255)]
    warp_config = {
        "type": "wireguard",
        "tag": "WARP-AntiFilter",
        "server": clean_ip,
        "server_port": 2408,
        "local_address": ["172.16.0.2/32"],
        "private_key": priv_key,
        "peer_public_key": "bmXOC+F1FxEMF9dyiK2H5/1SUtzH0JuVo51h2wPfgyo=",
        "reserved": reserved,
        "mtu": 1280
    }
    # تبدیل به متن لینک برای کاربر
    import json
    import base64
    config_str = json.dumps(warp_config)
    # خروجی نهایی که کاربر باید در Sing-box یا NekoBox وارد کند
"""

# جایگزینی بخش تولید کانفیگ قدیمی با این موتور جدید
# فرض بر این است که ربات از تابعی برای تولید کانفیگ استفاده می‌کند، ما آن بخش را آپدیت می‌کنیم
new_code = code.replace("    # --- بخش قدیمی تولید وارپ ---", antifilter_logic)

with open(bot_path, 'w', encoding='utf-8') as f:
    f.write(new_code)

print("✅ موتور ضد‌فیلترینگ WARP با موفقیت به ربات تزریق شد!")
