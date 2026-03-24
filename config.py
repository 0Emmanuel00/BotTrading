import os
from dotenv import load_dotenv

load_dotenv()

# ── API Binance Testnet ──────────────────────────────────────────────
API_KEY    = os.getenv("BINANCE_API_KEY", "")
API_SECRET = os.getenv("BINANCE_API_SECRET", "")
MODE       = os.getenv("MODE", "testnet")          # "testnet" ou "live"

# ── Paramètres de trading ────────────────────────────────────────────
SYMBOL          = os.getenv("SYMBOL", "BTC/USDC")
TIMEFRAME       = os.getenv("TIMEFRAME", "3m")
LEVERAGE        = int(os.getenv("LEVERAGE", 10))
TRADE_AMOUNT    = float(os.getenv("TRADE_AMOUNT_USDC", 100))

# ── Indicateurs techniques ───────────────────────────────────────────
EMA_PERIOD      = 200
RSI_PERIOD      = 14
RSI_OVERSOLD    = 35
RSI_OVERBOUGHT  = 65
BB_PERIOD       = 20
BB_STD          = 2.0

# ── Gestion du risque ────────────────────────────────────────────────
STOP_LOSS_PCT   = float(os.getenv("STOP_LOSS_PCT", 0.01))    # 1%
TAKE_PROFIT_PCT = float(os.getenv("TAKE_PROFIT_PCT", 0.02))  # 2%
