<div align='center'>

# 📘 AutoVless v3 — آموزش صفر تا صد

### از خالی بودن گیت‌هاب تا رباتی که روی VPS اوبونتو ۲۴ ساعته می‌چرخد

**By ARjey™**

</div>

---

## 🗺 فهرست

1. [پیش‌نیازها](#۱-پیشنیازها)
2. [گرفتن کلیدهای تلگرام](#۲-گرفتن-کلیدهای-تلگرام)
3. [ریختن فایل‌ها در گیت‌هاب (سه روش)](#۳-ریختن-فایلها-در-گیتهاب)
4. [اتصال به VPS](#۴-اتصال-به-vps)
5. [نصب یک‌خطی](#۵-نصب-یکخطی)
6. [پر کردن env](#۶-پر-کردن-env)
7. [تست سلامت و تست سرعت](#۷-تست-سلامت-و-تست-سرعت)
8. [روشن کردن ربات](#۸-روشن-کردن-ربات)
9. [دامنه و SSL برای لینک اشتراک](#۹-دامنه-و-ssl-اختیاری-ولی-توصیه-میشود)
10. [آپدیت، بکاپ، ری‌استارت](#۱۰-آپدیت-بکاپ-ریاستارت)
11. [تنظیم سرعت بر اساس قدرت VPS](#۱۱-تنظیم-سرعت-بر-اساس-قدرت-vps)
12. [عیب‌یابی](#۱۲-عیبیابی)
13. [چک‌لیست نهایی](#۱۳-چکلیست-نهایی)

---

## ۱) پیش‌نیازها

| چیز | توضیح |
|---|---|
| 🖥 VPS | اوبونتو ۲۲.۰۴ یا ۲۴.۰۴ · حداقل ۱ هسته / ۱ گیگ رم · **خارج از ایران** |
| 🔑 دسترسی root | با پسورد یا کلید SSH |
| 🤖 ربات تلگرام | از @BotFather |
| 🔐 کلیدهای تلگرام | `API_ID` و `API_HASH` از my.telegram.org |
| 🐙 اکانت گیت‌هاب | برای نگه‌داری سورس (وصل است ✅) |
| ☁️ اکانت کلودفلر | **کاربران** خودشان می‌سازند، تو لازم نداری |

> 💡 پیشنهاد لوکیشن سرور: **آلمان، هلند، فرانسه یا فنلاند**. هم به کلودفلر نزدیک است
> هم به ایران؛ نتیجه: پینگ کمتر و اسکن دقیق‌تر.

---

## ۲) گرفتن کلیدهای تلگرام

### الف) API_ID و API_HASH

1. برو به <https://my.telegram.org> و با شماره‌ات وارد شو.
2. `API development tools` را بزن.
3. یک اپ بساز (اسم و شورت‌نیم دلخواه، مثلاً `AutoVless`).
4. دو مقدار `App api_id` و `App api_hash` را کپی کن.

### ب) BOT_TOKEN

1. در تلگرام به @BotFather پیام بده.
2. `/newbot` → اسم ربات → یوزرنیم ربات (باید به `bot` ختم شود).
3. توکنی مثل `1234567890:AA...` می‌دهد. کپی کن.
4. اختیاری ولی حرفه‌ای:
   - `/setdescription` توضیح ربات
   - `/setabouttext` درباره
   - `/setuserpic` عکس پروفایل
   - `/setcommands` و این لیست را پیست کن:
     ```
     start - منوی اصلی
     help - راهنمای اتصال
     apps - برنامه‌ها و لینک دانلود
     status - وضعیت زنده شبکه
     donate - حمایت از ما
     ```

### ج) آیدی عددی خودت (برای ادمین)

به @userinfobot پیام بده، عدد `Id` را بردار. همان مقدار `ADMIN_IDS` است.

---

## ۳) ریختن فایل‌ها در گیت‌هاب

سه روش داری. **روش B ساده‌ترین است.**

### 🅰️ روش A — از خود VPS (تمیزترین)

روی سرور:

```bash
# ابزارها
apt update && apt install -y git unzip

# فایل زیپ پروژه را آپلود کن (از کامپیوتر خودت):
#   scp AutoVless-v3.zip root@SERVER_IP:/root/
cd /root
unzip AutoVless-v3.zip -d AutoVless
cd AutoVless

# هویت گیت
git config --global user.name 'arjeyproject'
git config --global user.email 'you@example.com'

git init
git add .
git commit -m 'AutoVless v3: turbo clean-IP engine, multi-protocol, VPS ready'
git branch -M main

# با توکن گیت‌هاب پوش کن (پایین‌تر ساخت توکن توضیح داده شده)
git remote add origin https://github.com/arjeyproject/AutoVless.git
git push -u origin main --force
```

**ساخت Personal Access Token گیت‌هاب:**
GitHub → عکس پروفایل → `Settings` → پایین صفحه `Developer settings` →
`Personal access tokens` → `Tokens (classic)` → `Generate new token (classic)` →
تیک `repo` → `Generate`. رشته‌ی `ghp_...` را کپی کن.
وقت پوش، به‌جای پسورد **همین توکن** را بزن (یوزرنیم = `arjeyproject`).

### 🅱️ روش B — آپلود از مرورگر (بدون ترمینال)

1. فایل زیپ را روی کامپیوترت **اکسترکت** کن.
2. برو <https://github.com/arjeyproject/AutoVless>
3. اگر ریپو محتوا دارد و می‌خواهی از نو شروع کنی: `Settings` → پایین →
   `Delete this repository` → سپس یک ریپوی نو با همین اسم بساز.
4. در صفحه‌ی ریپو: `Add file` → `Upload files`
5. **همه‌ی فایل‌ها و پوشه‌ها** (`scripts/` و `systemd/` را هم) را با drag & drop بریز.
6. پایین بنویس `AutoVless v3` و `Commit changes` را بزن.

> ⚠️ فایل `.env` را **هرگز** آپلود نکن. فقط `.env.example`. توکن ربات لو می‌رود.

### 🅲 روش C — GitHub Desktop

نصب GitHub Desktop → `File` → `Clone repository` → انتخاب `AutoVless` →
فایل‌های اکسترکت‌شده را داخل پوشه‌ی کلون‌شده بریز → پیام کامیت بنویس →
`Commit to main` → `Push origin`.

---

## ۴) اتصال به VPS

```bash
# ویندوز: PowerShell یا PuTTY | مک/لینوکس: Terminal
ssh root@SERVER_IP
```

اولین کار روی سرور نو:

```bash
apt update && apt upgrade -y
timedatectl set-timezone Asia/Tehran
```

---

## ۵) نصب یک‌خطی

```bash
cd /root
git clone https://github.com/arjeyproject/AutoVless.git
cd AutoVless
sudo bash scripts/install.sh
```

نصب‌کننده این کارها را می‌کند:

| مرحله | کار |
|---|---|
| ۱ | نصب python3، venv، git، کتابخانه‌های build |
| ۲ | تیون کرنل: بازه‌ی پورت، `tcp_tw_reuse`، `nofile=1048576` (لازمِ اسکن موازی) |
| ۳ | ساخت یوزر سرویس `autovless` (ربات با root اجرا نمی‌شود) |
| ۴ | کپی فایل‌ها به `/opt/autovless` |
| ۵ | ساخت venv و نصب `requirements.txt` |
| ۶ | ساخت `.env` از نمونه با دسترسی ۶۰۰ |
| ۷ | فایروال: SSH + پورت وب |
| ۸ | نصب و فعال‌سازی سرویس systemd |

---

## ۶) پر کردن env

```bash
sudo nano /opt/autovless/.env
```

حداقل چیزهایی که باید پر شود:

```ini
API_ID=1234567
API_HASH=abcdef0123456789abcdef0123456789
BOT_TOKEN=1234567890:AAA...

BRAND=@AutoVless
CHANNEL_ID=@AutoVless
SUPPORT_ID=@ArJey
ADMIN_IDS=123456789

# اگر فقط آی‌پی داری:
PUBLIC_BASE_URL=http://SERVER_IP:8080
# اگر دامنه داری (بهتر):
# PUBLIC_BASE_URL=https://sub.yourdomain.com
```

ذخیره: `Ctrl+O` → `Enter` → خروج: `Ctrl+X`

> 🔴 مهم: ربات باید **ادمین کانال** `CHANNEL_ID` باشد، وگرنه عضویت اجباری کار نمی‌کند.
> اگر کانال نداری، `FORCE_JOIN=false` بگذار.

---

## ۷) تست سلامت و تست سرعت

```bash
cd /opt/autovless

# بررسی تنظیمات و شبکه
./venv/bin/python main.py --doctor

# اندازه‌گیری واقعی سرعت موتور اسکن
bash scripts/speedtest.sh
```

خروجی سالم `--scan` چیزی شبیه این است:

```
[1/2] clean-ip cycle ...
      {"at": ..., "tested": 500, "passed": 180, "seconds": 24.6, "cycles": 1}
cache: {"total": 640, "alive": 180, "fast": 96, "avg_ms": 88.4, "best_ms": 41.2}
```

`fast` یعنی تعداد آی‌پی زیر ۱۰۰ میلی‌ثانیه. هر چه بیشتر، پینگ کاربرها بهتر.
اگر `fast` کمتر از ۲۰ بود، لوکیشن سرورت به کلودفلر دور است یا پروایدر محدودیت دارد.

---

## ۸) روشن کردن ربات

```bash
sudo systemctl start autovless
sudo systemctl status autovless --no-pager
sudo journalctl -u autovless -f          # لاگ زنده، خروج با Ctrl+C
```

در لاگ باید ببینی:

```
[db] ready
[cache] warming clean-IP pool ...
[cache] {"total": ..., "alive": ..., "fast": ...}
[relay] warming ProxyIP pool ...
[autoheal] daemon started
[web] listening on 0.0.0.0:8080
[bot] starting ...
```

حالا در تلگرام به ربات `/start` بده. ✅

صفحه‌ی سلامت: `http://SERVER_IP:8080/health`

> ⏳ **بار اول ۳۰ تا ۶۰ ثانیه** صبر کن؛ استخر گرم دارد پر می‌شود. بعد از آن
> سرویس‌دهی چند ثانیه‌ای است.

---

## ۹) دامنه و SSL (اختیاری ولی توصیه می‌شود)

بعضی کلاینت‌های iOS لینک اشتراک `http://` را قبول نمی‌کنند. با دامنه و SSL
مشکل حل می‌شود:

```bash
apt install -y nginx certbot python3-certbot-nginx

# در کلودفلر یا DNS دامنه‌ات: یک رکورد A بساز
#   sub.yourdomain.com  ->  SERVER_IP   (پروکسی: خاموش / DNS only)

cat > /etc/nginx/sites-available/autovless <<'EOF'
server {
    listen 80;
    server_name sub.yourdomain.com;
    location / {
        proxy_pass http://127.0.0.1:8080;
        proxy_set_header Host $host;
        proxy_set_header X-Real-IP $remote_addr;
    }
}
EOF

ln -sf /etc/nginx/sites-available/autovless /etc/nginx/sites-enabled/
nginx -t && systemctl reload nginx
certbot --nginx -d sub.yourdomain.com --redirect -n --agree-tos -m you@example.com
ufw allow 80,443/tcp
```

بعد در `.env`:

```ini
PUBLIC_BASE_URL=https://sub.yourdomain.com
```

```bash
sudo systemctl restart autovless
```

---

## ۱۰) آپدیت، بکاپ، ری‌استارت

```bash
# آپدیت از گیت‌هاب (با بکاپ خودکار دیتابیس)
sudo bash /opt/autovless/scripts/update.sh

# بکاپ دستی
sudo bash /opt/autovless/scripts/backup.sh

# بکاپ خودکار روزانه ساعت ۴ بامداد
( crontab -l 2>/dev/null; echo '0 4 * * * bash /opt/autovless/scripts/backup.sh' ) | crontab -

# کنترل سرویس
sudo systemctl restart autovless
sudo systemctl stop autovless
sudo systemctl enable autovless      # اجرای خودکار بعد از ری‌بوت
```

---

## ۱۱) تنظیم سرعت بر اساس قدرت VPS

در `.env` این مقادیر را ست کن:

| VPS | `SCAN_WORKERS` | `SCAN_TIMEOUT` | `CACHE_TARGET` | `CACHE_REFRESH_SEC` |
|---|---|---|---|---|
| 🐢 ۱ هسته / ۵۱۲ مگ | `100` | `1.2` | `250` | `300` |
| 🚶 ۱ هسته / ۱ گیگ | `200` | `1.0` | `400` | `240` |
| 🏃 ۲ هسته / ۲ گیگ | `320` | `1.0` | `500` | `180` |
| 🚀 ۴ هسته / ۴ گیگ+ | `512` | `0.8` | `800` | `120` |

بعد از هر تغییر:

```bash
sudo systemctl restart autovless
```

> 🎯 برای رسیدن به پینگ زیر ۹۰: `SCAN_TIMEOUT=0.8` و `TARGET_PING_MS=90` بگذار.
> سخت‌گیرتر می‌شود ولی تعداد اندپوینت‌های تحویلی کمتر است. تعادل خوب: `1.0` و `100`.

---

## ۱۲) عیب‌یابی

<details>
<summary><b>ربات جواب نمی‌دهد</b></summary>

```bash
sudo journalctl -u autovless -n 100 --no-pager
```
معمولاً یعنی `API_ID/API_HASH/BOT_TOKEN` غلط است، یا سشن قبلی مانده:
```bash
sudo rm -f /opt/autovless/*.session*
sudo systemctl restart autovless
```
</details>

<details>
<summary><b>خطای Too Many Requests یا FloodWait</b></summary>

تلگرام محدود کرده. چند دقیقه صبر کن، ربات خودش ادامه می‌دهد. اگر مکرر شد،
تعداد پیام‌های ویرایشی را کم کن (`CACHE_REFRESH_SEC` بالاتر).
</details>

<details>
<summary><b>«ProxyIP pool is empty»</b></summary>

استخر رله سرد است:
```bash
cd /opt/autovless && ./venv/bin/python main.py --scan
sudo systemctl restart autovless
```
یا در تلگرام به‌عنوان ادمین `/refresh` بزن.
</details>

<details>
<summary><b>کانفیگ ساخته می‌شود ولی وصل نمی‌شود</b></summary>

۱. در کلاینت **Fragment** را روشن کن: `tlshello` · `10-20` · `10-20`
۲. در ربات یک بار «⚡️ اسکن مجدد آی‌پی تمیز» بزن
۳. اگر دامنه داری، پنل را با **دامنه اختصاصی** بساز (workers.dev روی SNI فیلتر می‌شود)
۴. اپراتورت را از «📶 اپراتور من» ست کن
۵. `CF_COMPAT_DATE` را پایین‌تر از ۲۰۲۳ نبر؛ بدون آن `cloudflare:sockets` وجود ندارد
</details>

<details>
<summary><b>اسکن کند است یا fast خیلی کم است</b></summary>

- `ulimit -n` را چک کن؛ باید بزرگ باشد: `ulimit -n` → اگر ۱۰۲۴ بود، `install.sh` را دوباره اجرا کن و سرور را ری‌بوت کن
- ممکن است پروایدرت اسکن پورت را ریت‌لیمیت کند: `SCAN_WORKERS` را کم و `SCAN_TIMEOUT` را کمی زیاد کن
- لوکیشن سرور را به آلمان/هلند عوض کن
</details>

<details>
<summary><b>لینک اشتراک باز نمی‌شود</b></summary>

```bash
curl -I http://127.0.0.1:8080/health
sudo ufw status
```
`PUBLIC_BASE_URL` باید دقیقاً همان آدرسی باشد که از بیرون قابل دسترسی است.
</details>

<details>
<summary><b>دیسک یا رم پر شد</b></summary>

```bash
du -sh /opt/autovless/*.db*
sudo journalctl --vacuum-size=100M
```
`CACHE_KEEP` را کم کن (مثلاً ۶۰۰).
</details>

---

## ۱۳) چک‌لیست نهایی

- [ ] `API_ID` · `API_HASH` · `BOT_TOKEN` در `.env` پر شده
- [ ] `ADMIN_IDS` آیدی عددی خودت را دارد
- [ ] ربات ادمین کانال `CHANNEL_ID` است (یا `FORCE_JOIN=false`)
- [ ] `PUBLIC_BASE_URL` از بیرون باز می‌شود
- [ ] `main.py --doctor` بدون خطا رد شد
- [ ] `scripts/speedtest.sh` مقدار `fast` بالای ۳۰ می‌دهد
- [ ] `systemctl is-enabled autovless` می‌گوید `enabled`
- [ ] `/start` در تلگرام منو را می‌آورد
- [ ] یک پنل تستی ساختی و زمان ساخت زیر ۴۵ ثانیه بود
- [ ] کرون بکاپ ست شده
- [ ] `.env` در گیت‌هاب آپلود **نشده**

---

<div align='center'>

🎉 تمام. رباتت ۲۴ ساعته می‌چرخد.

**By ARjey™**

</div>
