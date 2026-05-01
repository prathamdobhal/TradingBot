# 📈 Binance Futures Testnet Trading Bot

A Python CLI tool to place orders on Binance Futures Testnet (USDT-M).

## Setup

### 1. Clone the repo and install dependencies
```bash
git clone <your-repo-url>
cd trading_bot
python -m venv venv
source venv/bin/activate       # Windows: venv\Scripts\activate
pip install -r requirements.txt
```

### 2. Add your API Keys
Create a `.env` file in the root folder:
```
BINANCE_API_KEY=your_key_here
BINANCE_API_SECRET=your_secret_here
```
Get keys from: https://testnet.binancefuture.com

## How to Run

### Market Order (buy at current price)
```bash
python cli.py --symbol BTCUSDT --side BUY --type MARKET --quantity 0.01
```

### Limit Order (buy at specific price)
```bash
python cli.py --symbol ETHUSDT --side BUY --type LIMIT --quantity 0.1 --price 2000
```

### Sell Limit Order
```bash
python cli.py --symbol BTCUSDT --side SELL --type LIMIT --quantity 0.01 --price 99000
```

### Stop-Market Order (bonus)
```bash
python cli.py --symbol BTCUSDT --side SELL --type STOP_MARKET --quantity 0.01 --price 85000
```

## Assumptions
- Only USDT-M Futures testnet is supported
- Minimum quantity depends on the symbol (e.g., 0.001 BTC)
- Log files are saved in the `/logs` folder daily

## Project Structure
```
trading_bot/
├── bot/
│   ├── client.py        # Binance connection
│   ├── orders.py        # Order logic
│   ├── validators.py    # Input validation
│   └── logging_config.py
├── logs/                # Auto-generated log files
├── cli.py               # Run this file
├── .env                 # Your API keys (never share!)
└── requirements.txt
```