# ₿ Binance Futures Testnet Trading Bot

A clean, modular Python CLI application for placing orders on the **Binance Futures USDT-M Testnet**.  
Supports MARKET, LIMIT, and STOP_MARKET (bonus) orders with structured logging, full error handling, and an optional interactive guided mode.

---
I initially built the project to load the API key and Secret key from a .env file by importing the environment variables directly into the files where they were needed. However, due to some configuration issues the .env setup was not working properly.  To resolve this, I modified the project so that when the program starts, it prompts the user in the terminal to enter their API Key and Secret Key, after which the bot runs normally.  Sorry for this inconvenience. For development purposes, you can still take the API Key and Secret Key from my .env file if needed, although I understand that uploading such sensitive information publicly is not advisable.  I have also written the README file with the help of ChatGPT to explain the project and its setup clearly.

## Project Structure

```
trading_bot/
├── bot/
│   ├── __init__.py          # Package exports
│   ├── client.py            # Binance REST API client (auth, signing, HTTP)
│   ├── orders.py            # Order placement logic + formatted output
│   ├── validators.py        # Input validation with clear error messages
│   └── logging_config.py   # File + console logging setup
├── cli.py                   # CLI entry point (argparse)
├── logs/
│   └── trading_bot_YYYYMMDD.log   # Auto-created on first run
├── README.md
└── requirements.txt
```

---

## Setup

### 1. Get a Binance Futures Testnet Account

1. Go to [https://testnet.binancefuture.com](https://testnet.binancefuture.com)
2. Click **"Get Started"** and log in with GitHub or Google
3. Navigate to **API Key** tab → Generate a new API key
4. Copy your **API Key** and **Secret Key** (the secret is shown only once)

### 2. Clone & Install

```bash
git clone https://github.com/yourusername/trading_bot.git
cd trading_bot

python3 -m venv venv
source venv/bin/activate        # Windows: venv\Scripts\activate

pip install -r requirements.txt
```

### 3. Configure Credentials

**Option A — Environment variables (recommended):**
```bash
export BINANCE_API_KEY="your_api_key_here"
export BINANCE_API_SECRET="your_secret_here"
```

**Option B — Pass via CLI flags:**
```bash
python cli.py --api-key YOUR_KEY --api-secret YOUR_SECRET ...
```

**Option C — Interactive prompt:**  
If neither is provided, the bot will prompt you securely at startup.

---

## How to Run

### Place a MARKET order
```bash
# BUY 0.01 BTC at market price
python cli.py --symbol BTCUSDT --side BUY --type MARKET --quantity 0.01

# SELL 0.5 ETH at market price
python cli.py --symbol ETHUSDT --side SELL --type MARKET --quantity 0.5
```

### Place a LIMIT order
```bash
# SELL 0.01 BTC at $62,000 (GTC)
python cli.py --symbol BTCUSDT --side SELL --type LIMIT --quantity 0.01 --price 62000

# BUY 1.0 ETH at $3,000 with IOC time-in-force
python cli.py --symbol ETHUSDT --side BUY --type LIMIT --quantity 1.0 --price 3000 --tif IOC
```

### Place a STOP_MARKET order (bonus)
```bash
# Trigger a SELL if BTC drops to $52,000
python cli.py --symbol BTCUSDT --side SELL --type STOP_MARKET --quantity 0.01 --price 52000
```

### Interactive guided mode
```bash
python cli.py --interactive
```
Walks you through symbol → side → type → quantity → price step by step.

### Debug logging
```bash
python cli.py --symbol BTCUSDT --side BUY --type MARKET --quantity 0.01 --log-level DEBUG
```

---

## Example Output

```
╔══════════════════════════════════════════════════╗
║   ₿  Binance Futures Testnet  •  Trading Bot    ║
║          USDT-M Perpetual Futures                ║
╚══════════════════════════════════════════════════╝

🌐  Connected to Binance Futures Testnet (server time: 1720951321482)

┌─ ORDER REQUEST ─────────────────────────────
│  Symbol     : BTCUSDT
│  Side       : BUY
│  Type       : MARKET
│  Quantity   : 0.01
└─────────────────────────────────────────────
┌─ ORDER RESPONSE ────────────────────────────
│  Order ID   : 4751923847
│  Client OID : x-Tnagmt8N3f2HdVi0kQ
│  Symbol     : BTCUSDT
│  Side       : BUY
│  Type       : MARKET
│  Status     : FILLED
│  Exec Qty   : 0.010
│  Avg Price  : 57821.30000
└─────────────────────────────────────────────
✅  MARKET order placed successfully!
```

---

## CLI Reference

| Flag | Required | Description |
|---|---|---|
| `--symbol` | Yes | Trading pair, e.g. `BTCUSDT` |
| `--side` | Yes | `BUY` or `SELL` |
| `--type` | Yes | `MARKET`, `LIMIT`, or `STOP_MARKET` |
| `--quantity` | Yes | Order size in base asset |
| `--price` | For LIMIT/STOP | Limit price or stop trigger price |
| `--tif` | No | Time-in-force: `GTC` (default), `IOC`, `FOK` |
| `--api-key` | * | API key (or env var) |
| `--api-secret` | * | API secret (or env var) |
| `--log-level` | No | `DEBUG`, `INFO`, `WARNING`, `ERROR` |
| `--interactive` | No | Launch step-by-step guided mode |

---

## Logging

Logs are written to `logs/trading_bot_YYYYMMDD.log` and include:

- All API requests (URL, parameters, minus signature)
- All API responses (status code, body excerpt)
- Validation errors and warnings
- Network failures with traceback context

Console output shows `WARNING` and above only; the log file captures everything.

---

## Error Handling

| Error Type | Handling |
|---|---|
| Invalid input (symbol, qty, price) | `ValidationError` caught before any API call |
| Binance API error (e.g. -1121) | `BinanceAPIError` with code + message printed |
| Network timeout / connection refused | `BinanceNetworkError` with clear message |
| Missing required args | Printed and exits with code 1 |
| Missing credentials | Prompts interactively |

---

## Assumptions

1. **Testnet only** — The base URL is hardcoded to `https://testnet.binancefuture.com`. Do not use real API keys with this bot.
2. **USDT-M Perpetual Futures** — All orders target the USDT-margined futures market.
3. **No position management** — The bot places orders only; it does not track open positions or PnL.
4. **Quantity precision** — The bot sends the quantity as-is. For production use, you would need to fetch `LOT_SIZE` filters from `exchangeInfo` and round accordingly.
5. **`reduceOnly` is off by default** — Pass `--reduce-only` (if you extend the CLI) to enable.

---

## Dependencies

```
requests>=2.31.0
```

Only the Python standard library + `requests`. No heavy SDKs required.
