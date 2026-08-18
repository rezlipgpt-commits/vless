# -*- coding: utf-8 -*-
"""AutoVless v3 | Rich content pages (guide / apps / donate / status).
همه با HTML تلگرام و اموجی. امضا انتهای همه‌ی صفحه‌ها می‌آید.
"""
from config import (BRAND, BTC_ADDR, CHANNEL_ID, ETH_ADDR, SUPPORT_ID,
                    TARGET_PING_MS, USDT_TRC20)
from texts import LINE, sign

# ------------------------------------------------------------ clients data
CLIENTS = {
    'android': [
        ('v2rayNG', '⭐ ️ محبوب‌ترین، Fragment دارد',
         'https://play.google.com/store/apps/details?id=com.v2ray.ang'),
        ('Hiddify Next', '🏆 پیشنهاد ما، هوشمند و ساده',
         'https://play.google.com/store/apps/details?id=app.hiddify.com'),
        ('NekoBox for Android', '🧰 حرفه‌ای، همه‌ی پروتکل‌ها',
         'https://play.google.com/store/apps/details?id=io.nekohasekai.sagernet'),
        ('sing-box (SFA)', '⚙️ هسته رسمی sing-box',
         'https://play.google.com/store/apps/details?id=io.nekohasekai.sfa'),
        ('Karing', '🎯 سریع و چند‌سکویی',
         'https://play.google.com/store/apps/details?id=com.karing.app'),
        ('FlClash', '🧩 Clash/Mihomo مدرن',
         'https://github.com/chen08209/FlClash/releases'),
        ('v2rayNG (GitHub APK)', '📦 نسخه مستقیم، بدون گوگل‌پلی',         'https://github.com/2dust/v2rayNG/releases'),
    ],
    'ios': [
        ('Streisand', '🥇 رایگان و بهترین گزینه iOS',
         'https://apps.apple.com/app/streisand/id6450534064'),
        ('Karing', '⚡ ️ رایگان، iPhone/iPad/Mac/TV',
         'https://apps.apple.com/app/karing/id6472431552'),
        ('V2Box', '🧊 رایگان، ساده',
         'https://apps.apple.com/app/v2box-v2ray-client/id6446814690'),
        ('Shadowrocket', '💎 پولی ($2.99) اما بی‌رقیب',
         'https://apps.apple.com/app/shadowrocket/id932747118'),
        ('Stash', '🧠 پولی، Clash روی iOS',
         'https://apps.apple.com/app/stash/id1596063349'),
        ('sing-box (SFI)', '⚙️ هسته رسمی',
         'https://apps.apple.com/app/sing-box-vt/id6673731168'),
        ('Hiddify', '🏆 رایگان و فارسی',
         'https://apps.apple.com/app/hiddify-proxy-vpn/id6596777532'),
    ],
    'windows': [
        ('v2rayN', '⭐ ️ استاندارد ویندوز',
         'https://github.com/2dust/v2rayN/releases'),
        ('Hiddify Next', '🏆 پیشنهاد ما',
         'https://github.com/hiddify/hiddify-next/releases'),
        ('NekoRay / NekoBox', '🧰 حرفه‌ای',
         'https://github.com/MatsuriDayo/nekoray/releases'),
        ('Karing', '⚡ ️ سبک و سریع',
         'https://github.com/KaringX/karing/releases'),
        ('FlClash', '🧩 Clash مدرن',
         'https://github.com/chen08209/FlClash/releases'),
        ('Clash Verge Rev', '🎛 پیشرفته',
         'https://github.com/clash-verge-rev/clash-verge-rev/releases'),
    ],
    'mac': [
        ('Karing', '⚡ ️ App Store، رایگان',
         'https://apps.apple.com/app/karing/id6472431552'),
        ('Streisand', '🥇 App Store، رایگان',
         'https://apps.apple.com/app/streisand/id6450534064'),
        ('Hiddify Next', '🏆 dmg رسمی',
         'https://github.com/hiddify/hiddify-next/releases'),
        ('sing-box (SFM)', '⚙️ هسته رسمی',
         'https://apps.apple.com/app/sing-box-vt/id6673731168'),
        ('V2Box', '🧊 رایگان',
         'https://apps.apple.com/app/v2box-v2ray-client/id6446814690'),
        ('Clash Verge Rev', '🎛 پیشرفته',
         'https://github.com/clash-verge-rev/clash-verge-rev/releases'),
    ],
    'linux': [
        ('Hiddify Next', '🏆 AppImage/deb',
         'https://github.com/hiddify/hiddify-next/releases'),
        ('NekoRay', '🧰 حرفه‌ای',
         'https://github.com/MatsuriDayo/nekoray/releases'),
        ('FlClash', '🧩 Clash مدرن',
         'https://github.com/chen08209/FlClash/releases'),
        ('Karing', '⚡ ️ AppImage',
         'https://github.com/KaringX/karing/releases'),
        ('sing-box CLI', '⚙️ ترمینال، سرور و روتر',
         'https://github.com/SagerNet/sing-box/releases'),
        ('Xray-core CLI', '🧪 هسته خام',
         'https://github.com/XTLS/Xray-core/releases'),
    ],
    'other': [
        ('Android TV / Box', '📺 v2rayNG یا SFA همان نسخه اندروید',
         'https://play.google.com/store/apps/details?id=com.v2ray.ang'),
        ('Apple TV (tvOS)', '📺 Karing روی tvOS 17+',
         'https://apps.apple.com/app/karing/id6472431552'),
        ('روتر OpenWrt', '🛰 sing-box / passwall',
         'https://github.com/SagerNet/sing-box/releases'),
        ('مرورگر / موقت', '🌐 Hiddify Desktop',
         'https://github.com/hiddify/hiddify-next/releases'),
    ],
}

PLATFORM_TITLE = {
    'android': '🤖 <b>اندروید</b>',
    'ios': '🍏 <b>آیفون و آیپد (iOS)</b>',
    'windows': '🪟 <b>ویندوز</b>',
    'mac': '💻 <b>مک (macOS)</b>',
    'linux': '🐧 <b>لینوکس</b>',
    'other': '📺 <b>تلویزیون، روتر و سایر دستگاه‌ها</b>',
}

def apps_home(lang='fa'):
    if lang == 'fa':
        return sign(
            '📱 <b>برنامه‌های اتصال (کلاینت‌ها)</b>\n' + LINE + '\n'
            'کانفیگ‌های ' + BRAND + ' روی <b>همه‌ی دستگاه‌ها</b> کار می‌کند. '
            'دستگاهت را انتخاب کن تا لینک رسمی استور را بگیری. 👇\n\n'
            '🏆 <b>انتخاب ما:</b>\n'
            '├ اندروید: <b>Hiddify Next</b> (و v2rayNG با Fragment)\n'
            '├ آیفون: <b>Streisand</b> (رایگان) یا <b>Shadowrocket</b> (پولی)\n'
            '├ ویندوز: <b>v2rayN</b> یا <b>Hiddify Next</b>\n'
            '└ مک: <b>Karing</b>\n\n'
            '💡 تو از <b>v2rayNG</b> استفاده می‌کنی؛ انتخاب بدی نیست، ولی '
            '<b>Hiddify Next</b> هوشمندتر است: Fragment و تست خودکار و انتخاب '
            'سریع‌ترین نود را خودش انجام می‌دهد. برای iOS هم <b>Streisand</b> '
            'بهترین گزینه‌ی رایگان است.')
    return sign(
        '📱 <b>Client apps</b>\n' + LINE + '\n'
        + BRAND + ' configs work on <b>every device</b>. Pick your platform for '
        'official store links. 👇\n\n'
        '🏆 <b>Our picks:</b> Hiddify Next (Android), Streisand (iOS), '
        'v2rayN (Windows), Karing (macOS).')

def apps_platform(key, lang='fa'):
    rows = CLIENTS.get(key, [])
    head = PLATFORM_TITLE.get(key, '📱')
    lines = [head, LINE]
    for name, note, url in rows:
        lines.append('▪️ <a href="' + url + '">' + name + '</a> —  ' + note)
    lines.append('')
    if lang == 'fa':
        lines.append('🔗 <b>روش اتصال:</b> از منوی مدیریت پنل، دکمه‌ی '
                     '«لینک اشتراک» را بگیر و در برنامه از بخش '
                     '<code>Add from URL / Subscription</code> واردش کن. '
                     'بعد <b>Real Delay</b> بزن و سریع‌ترین نود را انتخاب کن. ⚡ ️')
    else:
        lines.append('🔗 Import the <b>subscription link</b> from your panel via '
                     '<code>Add from URL</code>, then run <b>Real Delay</b>.')
    return sign('\n'.join(lines))

def guide(lang='fa'):
    if lang == 'fa':
        return sign(
            '📚 <b>آموزش جامع استفاده از ربات و پروتکل‌ها</b>\n' + LINE + '\n'
            'اینجا بهت می‌گیم چطور مثل یک پرو از کانفیگ‌ها استفاده کنی! 👇\n\n'
            '⚡️ <b>پروتکل VLESS (مخصوص دور زدن فیلترینگ سخت)</b>\n'
            '🔸 <b>ویژگی:</b> ضد فیلتر، پینگ پایین، ایده‌آل برای اینستاگرام و یوتیوب.\n'
            '🔸 <b>نرم‌افزارهای پیشنهادی:</b>\n'
            '📱 اندروید: v2rayNG یا Hiddify Next\n'
            '🍏 آیفون: Streisand یا V2Box\n'
            '💻 ویندوز: v2rayN\n'
            '👈 <b>روش استفاده:</b> لینک‌های هشت‌تاییِ ربات رو کپی کن و تو برنامه Import کن.\n\n'
            '🛡 <b>پروتکل WARP / WireGuard (اینترنت آزاد و امن)</b>\n'
            '🔸 <b>ویژگی:</b> رمزنگاری فوق‌قوی، مناسب برای ترید، وب‌گردی امن و تغییر آی‌پی کل دستگاه.\n'
            '🔸 <b>نرم‌افزارهای پیشنهادی:</b>\n'
            '📱 اندروید و آیفون: برنامه رسمی WireGuard یا 1.1.1.1\n'
            '💻 ویندوز: WireGuard Client\n'
            '👈 <b>روش استفاده:</b> کانفیگی که ربات بهت میده رو دانلود کن و تو برنامه وایرگارد Import کن.\n\n'
            '💡 <b>نکات طلاییِ اتصال:</b>\n'
            '۱. اگه اینترنتت مخابراته، حتماً کانفیگ‌های پورت ۸۰ (بدون رعدوبرق) رو هم تست کن!\n'
            '۲. برای بهترین سرعت، در اپراتور من شبکه خودت رو انتخاب کن.\n\n'
            '❓ سوال داشتی: ' + SUPPORT_ID)
    return sign(
        '📖 <b>Connection guide</b>\n' + LINE + '\n'
        '<b>1️⃣ VLESS:</b> Anti-filter, low ping. Use v2rayNG/Hiddify.\n'
        '<b>2️⃣ WARP/WireGuard:</b> Secure, great for general browsing. Use WireGuard app.\n'
        '❓ Support: ' + SUPPORT_ID)

def donate(lang='fa'):
    if lang == 'fa':
        return sign(
            '❤️ <b>حمایت از ما</b>\n' + LINE + '\n'
            'این پروژه <b>کاملاً رایگان</b> است و هیچ محدودیتی برای تو نمی‌گذارد. 🌱\n'
            'هر حمایتی صرف <b>سرور، رله‌های سالم و توسعه‌ی ربات</b> می‌شود تا '
            'کانفیگ‌ها سریع‌تر و پایدارتر شوند. 🙏\n\n'
            '💚 <b>USDT</b>  <i>(شبکه TRC-20 · ترون)</i>\n'
            '<code>' + USDT_TRC20 + '</code>\n'
            '<i>ارزان‌ترین کارمزد، پیشنهاد ما ✅ </i>\n\n'
            '🟠 <b>BTC</b>\n'
            '<code>' + BTC_ADDR + '</code>\n\n'
            '🔷 <b>ETH</b>  <i>(اتریوم · ERC-20)</i>\n'
            '<code>' + ETH_ADDR + '</code>\n\n'
            '📌 روی هر آدرس بزن، خودش کپی می‌شود.\n'
            '⚠️ لطفاً شبکه را درست انتخاب کن؛ ارسال روی شبکه‌ی اشتباه = از دست '
            'رفتن دارایی.\n\n'
            '🌟 اگر توان مالی نداری، فقط ربات را به دوستانت معرفی کن: ' + CHANNEL_ID)
    return sign(
        '❤️ <b>Support us</b>\n' + LINE + '\n'
        'This project is <b>free</b>. Donations go to servers, healthy relays and '
        'development. 🙏\n\n'
        '💚 <b>USDT</b> <i>(TRC-20 · Tron)</i>\n<code>' + USDT_TRC20 + '</code>\n'
        '<i>Cheapest fees, recommended ✅ </i>\n\n'
        '🟠 <b>BTC</b> <i></i>\n<code>' + BTC_ADDR + '</code>\n\n'
        '🔷 <b>ETH</b> <i>(ERC-20)</i>\n<code>' + ETH_ADDR + '</code>\n\n'
        '📌 Tap an address to copy. ⚠️ Double-check the network.\n\n'
        '🌟 No budget? Just share the bot: ' + CHANNEL_ID)

def status(lang, st):
    c, p, s = st['cache'], st['pool'], st['stats']
    colos = ' · '.join(x['colo'] + '(' + str(x['n']) + ')' for x in c.get('colos', [])[:5])
    if lang == 'fa':
        return sign(
            '📊 <b>وضعیت زنده‌ی شبکه</b>\n' + LINE + '\n'
            '⚡ ️ <b>استخر آی‌پی تمیز</b>\n'
            '├ کل: <b>' + str(c['total']) + '</b>\n'
            '├ سالم: <b>' + str(c['alive']) + '</b>\n'
            '├ زیر ' + str(TARGET_PING_MS) + 'ms: <b>' + str(c['fast']) + '</b>\n'
            '├ میانگین پینگ: <b>' + str(c['avg_ms']) + ' ms</b>\n'
            '└ بهترین پینگ: <b>' + str(c['best_ms']) + ' ms</b>\n\n'
            '🛡️ <b>رله‌ها (ProxyIP)</b>\n'
            '├ کل: <b>' + str(p['total']) + '</b>\n'
            '├ سالم: <b>' + str(p['healthy']) + '</b>\n'
            '└ تاییدشده از داخل ورکر: <b>' + str(p['worker_verified']) + '</b>\n\n'
            '📍 دیتاسنترها: <code>' + (colos or '-') + '</code>\n\n'
            '👥 کاربران: <b>' + str(s['users']) + '</b> · پنل‌های فعال: <b>'
            + str(s['panels']) + '</b>\n'
            '⏱ میانگین زمان ساخت: <b>' + str(s['avg_build']) + ' ثانیه</b>')
    return sign(
        '📊 <b>Live network status</b>\n' + LINE + '\n'
        '⚡ ️ Clean IP pool: <b>' + str(c['alive']) + '</b> alive · <b>'
        + str(c['fast']) + '</b> under ' + str(TARGET_PING_MS) + 'ms · best <b>'
        + str(c['best_ms']) + ' ms</b>\n'
        '🛡️ Relays: <b>' + str(p['healthy']) + '</b> healthy · <b>'
        + str(p['worker_verified']) + '</b> worker-verified\n'
        '📍 Colos: <code>' + (colos or '-') + '</code>\n'
        '👥 Users: <b>' + str(s['users']) + '</b> · Panels: <b>' + str(s['panels'])
        + '</b> · Avg build <b>' + str(s['avg_build']) + 's</b>')

def operator_page(lang, current_label):
    if lang == 'fa':
        return sign(
            '📶 <b>اپراتور من</b>\n' + LINE + '\n'
            'هر اپراتور ایران پورت‌ها و مسیرهای متفاوتی را باز می‌گذارد. با انتخاب '
            'درست اپراتور، ربات فقط پورت‌هایی را تست می‌کند که روی شبکه‌ی تو '
            '<b>واقعاً</b> جواب می‌دهند؛ نتیجه: اسکن سریع‌تر و پینگ کمتر. ⚡ ️\n\n'
            'اپراتور فعلی: <b>' + current_label + '</b>\n\n'
            '👇 انتخاب کن، بعد یک بار <b>اسکن مجدد</b> بزن.')
    return sign('📶 <b>My operator</b>\n' + LINE + '\nPick your ISP so only the '
                'ports that actually work on your network get tested.\n\n'
                'Current: <b>' + current_label + '</b>')
