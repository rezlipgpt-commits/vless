# AutoVless v4

Telegram VLESS panel bot with fast warm IP cache, ProxyIP self-heal pool, Worker deploy flow, subscription endpoint, and Persian-first UX.

## quick start

```bash
cp .env.example .env
nano .env
python3 -m venv venv
source venv/bin/activate
pip install -r requirements.txt
python main.py --doctor
python main.py
```

## bot token in `.env`

Put these in `.env`:

```env
API_ID=12345678
API_HASH=your_telegram_api_hash
BOT_TOKEN=1234567890:AAxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxx
```

- `API_ID` + `API_HASH`: https://my.telegram.org
- `BOT_TOKEN`: `@BotFather`

## full install guide

See [INSTALL-FA.md](./INSTALL-FA.md)
