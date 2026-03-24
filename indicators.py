import pandas as pd
import pandas_ta as ta
from loguru import logger
from config import EMA_PERIOD, RSI_PERIOD, BB_PERIOD, BB_STD


def calculate_indicators(df: pd.DataFrame) -> pd.DataFrame:
    if len(df) < EMA_PERIOD:
        logger.warning(f"Pas assez de bougies ({len(df)}) pour calculer EMA{EMA_PERIOD}")
        return df

    # ── EMA 200 ──────────────────────────────────────────────────────
    df["ema200"] = ta.ema(df["close"], length=EMA_PERIOD)

    # ── RSI 14 ───────────────────────────────────────────────────────
    df["rsi"] = ta.rsi(df["close"], length=RSI_PERIOD)

    # ── Bollinger Bands ──────────────────────────────────────────────
    bb = ta.bbands(df["close"], length=BB_PERIOD, std=BB_STD)

    # Détection automatique des noms de colonnes générés par pandas_ta
    upper_col = [c for c in bb.columns if c.startswith("BBU")][0]
    mid_col   = [c for c in bb.columns if c.startswith("BBM")][0]
    lower_col = [c for c in bb.columns if c.startswith("BBL")][0]

    df["bb_upper"] = bb[upper_col]
    df["bb_mid"]   = bb[mid_col]
    df["bb_lower"] = bb[lower_col]

    return df


def get_signal(df: pd.DataFrame) -> str:
    if df.empty or len(df) < EMA_PERIOD:
        return "NONE"

    last = df.iloc[-2]

    close   = last["close"]
    ema200  = last["ema200"]
    rsi     = last["rsi"]
    bb_low  = last["bb_lower"]
    bb_high = last["bb_upper"]

    if pd.isna(ema200) or pd.isna(rsi) or pd.isna(bb_low):
        return "NONE"

    # ── Signal LONG ──────────────────────────────────────────────────
    if close > ema200 and rsi < 35 and close <= bb_low:
        logger.info(
            f"📈 Signal LONG | Close={close:.2f} EMA200={ema200:.2f} "
            f"RSI={rsi:.1f} BB_low={bb_low:.2f}"
        )
        return "LONG"

    # ── Signal SHORT ─────────────────────────────────────────────────
    if close < ema200 and rsi > 65 and close >= bb_high:
        logger.info(
            f"📉 Signal SHORT | Close={close:.2f} EMA200={ema200:.2f} "
            f"RSI={rsi:.1f} BB_high={bb_high:.2f}"
        )
        return "SHORT"

    return "NONE"
