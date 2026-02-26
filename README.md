# 🤖 Binance Futures Testnet Trading Bot

A structured Python trading bot for placing **Market**, **Limit**, and **Stop-Limit** orders on the **Binance Futures Testnet (USDT-M)**.

Built with clean architecture, comprehensive logging, input validation, and an enhanced CLI experience.

---

## 📋 Features

| Feature | Description |
|---------|-------------|
| **Market Orders** | Place instant market buy/sell orders |
| **Limit Orders** | Place limit orders at a specified price |
| **Stop-Limit Orders** ⭐ | Place stop-limit orders with trigger + limit price (bonus) |
| **Interactive Mode** ⭐ | Guided menu-driven trading interface (bonus) |
| **CLI Mode** | Direct command-line order placement with argparse-style options |
| **Input Validation** | Comprehensive validation for all parameters |
| **Structured Logging** | Rotating file logs + console output |
| **Error Handling** | Graceful handling of API, network, and input errors |
| **Account Info** | View balances, positions, and open orders |
| **Price Check** | Quick current price lookup |

---

## 🚀 Setup

### Prerequisites

- Python 3.8 or higher
- A [Binance Futures Testnet](https://testnet.binancefuture.com) account with API credentials

### 1. Clone the Repository

```bash
git clone https://github.com/YOUR_USERNAME/binance-futures-trading-bot.git
cd binance-futures-trading-bot
```

### 2. Create a Virtual Environment (recommended)

```bash
python -m venv venv

# Windows
venv\Scripts\activate

# macOS/Linux
source venv/bin/activate
```

### 3. Install Dependencies

```bash
pip install -r requirements.txt
```

### 4. Configure API Credentials

```bash
# Copy the example environment file
cp .env.example .env    # Linux/macOS
copy .env.example .env  # Windows
```

Edit `.env` and add your Binance Futures Testnet API credentials:

```env
BINANCE_TESTNET_API_KEY=your_api_key_here
BINANCE_TESTNET_API_SECRET=your_api_secret_here
```

> 🔑 **Get your API keys**: Log in to [https://testnet.binancefuture.com](https://testnet.binancefuture.com), navigate to API Management, and generate new credentials.

> ⚠️ **Security**: Never commit your `.env` file. It's already in `.gitignore`.

---

## 📖 Usage

### Quick Start — CLI Mode

```bash
# Test connectivity
python cli.py ping

# Check current BTC price
python cli.py price --symbol BTCUSDT

# View account info
python cli.py account
```

### Place Orders — CLI Mode

#### Market Order (Buy)

```bash
python cli.py order --symbol BTCUSDT --side BUY --type MARKET --quantity 0.001
```

#### Market Order (Sell)

```bash
python cli.py order --symbol ETHUSDT --side SELL --type MARKET --quantity 0.01
```

#### Limit Order

```bash
python cli.py order --symbol BTCUSDT --side BUY --type LIMIT --quantity 0.001 --price 50000
```

#### Stop-Limit Order (Bonus)

```bash
python cli.py order --symbol BTCUSDT --side BUY --type STOP_LIMIT --quantity 0.001 --price 50100 --stop-price 50000
```

#### Short-form Options

```bash
python cli.py order -s BTCUSDT -S BUY -t MARKET -q 0.001
```

### Interactive Mode (Bonus)

Launch the guided, menu-driven interface:

```bash
python cli.py interactive
```

This provides:
- Step-by-step order placement
- Live price display before setting limit prices
- Order confirmation prompts
- View open orders and account info
- Clean, navigable menu system

### Help

```bash
# General help
python cli.py --help

# Order command help
python cli.py order --help
```

---

## 📁 Project Structure

```
trading_bot/
├── bot/
│   ├── __init__.py          # Package initialization
│   ├── client.py            # Binance API client wrapper (REST + HMAC signing)
│   ├── orders.py            # Order placement logic & response formatting
│   ├── validators.py        # Input validation with detailed error messages
│   └── logging_config.py    # Structured logging configuration
├── logs/                    # Log files (auto-generated)
│   ├── market_order_demo.log
│   └── limit_order_demo.log
├── cli.py                   # CLI entry point (Click-based)
├── requirements.txt         # Python dependencies
├── .env.example             # Environment variable template
├── .gitignore               # Git ignore rules
└── README.md                # This file
```

### Architecture

```
┌─────────────┐     ┌──────────────┐     ┌──────────────┐
│   CLI Layer  │────▶│  Order Logic  │────▶│  API Client  │
│   (cli.py)   │     │  (orders.py)  │     │  (client.py) │
└─────────────┘     └──────────────┘     └──────────────┘
       │                    │                     │
       ▼                    ▼                     ▼
┌─────────────┐     ┌──────────────┐     ┌──────────────┐
│  Click CLI   │     │  Validators   │     │  Binance API │
│  Framework   │     │(validators.py)│     │   Testnet    │
└─────────────┘     └──────────────┘     └──────────────┘
                           │
                           ▼
                    ┌──────────────┐
                    │   Logging     │
                    │(logging_cfg) │
                    └──────────────┘
```

---

## 📊 Example Output

### Market Order

```
╔══════════════════════════════════════════════╗
║           📋 ORDER REQUEST SUMMARY           ║
╠══════════════════════════════════════════════╣
║  Symbol     : BTCUSDT                        ║
║  Side       : BUY                            ║
║  Type       : MARKET                         ║
║  Quantity   : 0.001                          ║
╚══════════════════════════════════════════════╝

╔══════════════════════════════════════════════╗
║           ✅ ORDER RESPONSE DETAILS           ║
╠══════════════════════════════════════════════╣
║  Order ID      : 123456789                   ║
║  Status        : FILLED                      ║
║  Executed Qty  : 0.001                       ║
║  Avg Price     : 97500.00                    ║
╚══════════════════════════════════════════════╝

🎉 Order placed successfully!
```

---

## 📝 Logging

All API requests, responses, and errors are logged to rotating log files in the `logs/` directory.

- **Console**: Shows `INFO` level and above (concise format)
- **Log Files**: Records `DEBUG` level and above (detailed format with timestamps, function names, line numbers)
- **Rotation**: Files rotate at 5MB, keeping 3 backups

Log format example:
```
2026-02-26 15:30:00 │ INFO     │ trading_bot │ place_order:42 │ Placing MARKET BUY order: 0.001 BTCUSDT @ MARKET
2026-02-26 15:30:01 │ DEBUG    │ trading_bot │ _request:98    │ API Response: HTTP 200
```

---

## ⚠️ Assumptions

1. **Testnet Only**: This bot is configured exclusively for Binance Futures Testnet. It uses `https://testnet.binancefuture.com` as the base URL.
2. **USDT-M Futures**: All orders are placed on USDT-margined perpetual futures contracts.
3. **No Real Funds**: Testnet uses virtual funds. No real money is at risk.
4. **Symbol Validation**: The bot warns on unrecognized symbols but still forwards the request to Binance (the API will reject truly invalid symbols).
5. **Clock Sync**: The bot uses `recvWindow=5000` to allow for reasonable clock differences between the client and server.
6. **Quantity Precision**: The bot sends quantities as-is. Binance may reject orders with invalid precision (e.g., too many decimal places for certain symbols).

---

## 🔧 Troubleshooting

| Issue | Solution |
|-------|----------|
| `Missing API credentials` | Ensure `.env` file exists with valid keys |
| `API ping failed` | Check internet connection and testnet status |
| `Timestamp for this request is outside of the recvWindow` | Your system clock may be out of sync |
| `Invalid quantity` | Check minimum quantity for the symbol on testnet |
| `Order would immediately trigger` | For STOP_LIMIT orders, ensure stop price is appropriate for current market |

---

## 📜 License

This project is created as part of an application task. Feel free to review and evaluate.

---

## 👤 Author

Built with ❤️ for the Trading Bot Developer application task.
