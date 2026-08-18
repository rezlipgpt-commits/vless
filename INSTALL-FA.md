# راهنمای نصب AutoVless v4

این راهنما برای اوبونتو 20.04 ، 22.04 و 24.04 نوشته شده.

## 1) گرفتن سورس

```bash
git clone https://github.com/rezlipgpt-commits/vless.git
cd vless
```

یا اگر سورس از قبل روی سرور هست:

```bash
cd /opt/autovless
```

## 2) ساخت virtualenv و نصب وابستگی‌ها

```bash
python3 -m venv venv
source venv/bin/activate
pip install --upgrade pip wheel
pip install -r requirements.txt
```

## 3) ساخت فایل .env

فایل نمونه را کپی کن:

```bash
cp .env.example .env
```

بعد با ادیتور بازش کن:

```bash
nano .env
```

## 4) اضافه کردن توکن ربات به .env

داخل فایل `.env` این 3 مقدار اجباری را پر کن:

```env
API_ID=12345678
API_HASH=your_telegram_api_hash
BOT_TOKEN=1234567890:AAxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxx
```

### از کجا بگیری؟

- `API_ID` و `API_HASH` از: `https://my.telegram.org`
- `BOT_TOKEN` از: `@BotFather`

## 5) حداقل تنظیمات مهم

این‌ها را هم بهتره ست کنی:

```env
ADMIN_IDS=123456789
CHANNEL_ID=@YourChannel
CHANNEL_ID_2=@YourSecondChannel
SUPPORT_ID=@YourSupportId
PUBLIC_BASE_URL=http://SERVER_IP:8080
```

اگر دامنه داری بهتره این شکلی باشد:

```env
PUBLIC_BASE_URL=https://sub.yourdomain.com
```

## 6) تست سلامت

```bash
python main.py --doctor
```

اگر خروجی `all good` دیدی، یعنی اوضاع خوبه.

## 7) اجرای دستی

```bash
python main.py
```

یا:

```bash
bash start.sh
```

## 8) نصب به صورت سرویس systemd

اگر می‌خوای بعد از ریبوت هم خودکار بالا بیاد:

```bash
sudo cp systemd/autovless.service /etc/systemd/system/autovless.service
sudo systemctl daemon-reload
sudo systemctl enable autovless
sudo systemctl start autovless
```

و برای لاگ:

```bash
journalctl -u autovless -f
```

## 9) روش سریع با اسکریپت نصب

اگر خواستی خودکار نصب شود:

```bash
sudo bash scripts/install.sh
```

بعدش فقط این فایل را ویرایش کن:

```bash
nano /opt/autovless/.env
```

## 10) اگر ربات بالا نیامد

این‌ها را چک کن:

```bash
python main.py --doctor
journalctl -u autovless -n 100 --no-pager
cat /var/log/autovless/bot.err.log
```

## نکته امنیتی خیلی مهم

فایل‌های بکاپ env مثل `.env.bak` نباید داخل گیت بمانند. توکن ربات و کلیدهای کلودفلر را فقط داخل `.env` نگه دار.
