import ccxt
from loguru import logger
from config import (
    SYMBOL, TRADE_AMOUNT, LEVERAGE,
    STOP_LOSS_PCT, TAKE_PROFIT_PCT
)


class Trader:
    """
    Gère les ordres, le stop-loss et le take-profit.
    Fonctionne en Spot Margin Isolé sur Binance Testnet.
    """

    def __init__(self, exchange: ccxt.binance):
        self.exchange    = exchange
        self.position    = None   # "LONG", "SHORT" ou None
        self.entry_price = None
        self.sl_price    = None
        self.tp_price    = None
        self.qty         = None

    # ─────────────────────────────────────────────────────────────────
    # Données de marché
    # ─────────────────────────────────────────────────────────────────

    def fetch_ohlcv(self, timeframe: str, limit: int = 300):
        """Récupère les bougies OHLCV et les retourne en DataFrame."""
        import pandas as pd
        try:
            raw = self.exchange.fetch_ohlcv(SYMBOL, timeframe=timeframe, limit=limit)
            df  = pd.DataFrame(raw, columns=["timestamp", "open", "high", "low", "close", "volume"])
            df["timestamp"] = pd.to_datetime(df["timestamp"], unit="ms")
            return df
        except Exception as e:
            logger.error(f"Erreur fetch_ohlcv : {e}")
            return pd.DataFrame()

    def get_current_price(self) -> float:
        """Retourne le dernier prix du ticker."""
        try:
            ticker = self.exchange.fetch_ticker(SYMBOL)
            return float(ticker["last"])
        except Exception as e:
            logger.error(f"Erreur fetch_ticker : {e}")
            return 0.0

    def get_usdc_balance(self) -> float:
        """Retourne le solde USDC disponible."""
        try:
            balance = self.exchange.fetch_balance()
            return float(balance.get("USDC", {}).get("free", 0))
        except Exception as e:
            logger.error(f"Erreur fetch_balance : {e}")
            return 0.0

    # ─────────────────────────────────────────────────────────────────
    # Gestion des positions
    # ─────────────────────────────────────────────────────────────────

    def open_position(self, signal: str):
        """Ouvre une position LONG ou SHORT."""
        if self.position is not None:
            logger.debug("Position déjà ouverte, on ignore le signal.")
            return

        price = self.get_current_price()
        if price <= 0:
            return

        # Quantité = (capital × levier) / prix
        qty = round((TRADE_AMOUNT * LEVERAGE) / price, 6)

        try:
            if signal == "LONG":
                order = self.exchange.create_market_buy_order(SYMBOL, qty)
                self.sl_price = round(price * (1 - STOP_LOSS_PCT), 2)
                self.tp_price = round(price * (1 + TAKE_PROFIT_PCT), 2)

            elif signal == "SHORT":
                order = self.exchange.create_market_sell_order(SYMBOL, qty)
                self.sl_price = round(price * (1 + STOP_LOSS_PCT), 2)
                self.tp_price = round(price * (1 - TAKE_PROFIT_PCT), 2)

            else:
                return

            self.position    = signal
            self.entry_price = price
            self.qty         = qty

            logger.success(
                f"✅ Position {signal} ouverte | "
                f"Prix={price:.2f} Qté={qty} "
                f"SL={self.sl_price:.2f} TP={self.tp_price:.2f}"
            )

        except Exception as e:
            logger.error(f"Erreur ouverture ordre {signal} : {e}")

    def close_position(self, reason: str = "signal"):
        """Ferme la position en cours."""
        if self.position is None:
            return

        try:
            price = self.get_current_price()

            if self.position == "LONG":
                self.exchange.create_market_sell_order(SYMBOL, self.qty)
            elif self.position == "SHORT":
                self.exchange.create_market_buy_order(SYMBOL, self.qty)

            pnl = self._calc_pnl(price)
            logger.success(
                f"🔒 Position {self.position} fermée ({reason}) | "
                f"Entrée={self.entry_price:.2f} Sortie={price:.2f} PnL={pnl:+.2f} USDC"
            )

        except Exception as e:
            logger.error(f"Erreur fermeture position : {e}")

        finally:
            self._reset()

    # ─────────────────────────────────────────────────────────────────
    # Vérification SL / TP
    # ─────────────────────────────────────────────────────────────────

    def check_sl_tp(self):
        """Vérifie si le stop-loss ou take-profit est atteint."""
        if self.position is None:
            return

        price = self.get_current_price()
        if price <= 0:
            return

        if self.position == "LONG":
            if price <= self.sl_price:
                logger.warning(f"🛑 Stop-Loss atteint ({price:.2f} ≤ {self.sl_price:.2f})")
                self.close_position("stop-loss")
            elif price >= self.tp_price:
                logger.success(f"🎯 Take-Profit atteint ({price:.2f} ≥ {self.tp_price:.2f})")
                self.close_position("take-profit")

        elif self.position == "SHORT":
            if price >= self.sl_price:
                logger.warning(f"🛑 Stop-Loss atteint ({price:.2f} ≥ {self.sl_price:.2f})")
                self.close_position("stop-loss")
            elif price <= self.tp_price:
                logger.success(f"🎯 Take-Profit atteint ({price:.2f} ≤ {self.tp_price:.2f})")
                self.close_position("take-profit")

    # ─────────────────────────────────────────────────────────────────
    # Utilitaires
    # ─────────────────────────────────────────────────────────────────

    def _calc_pnl(self, exit_price: float) -> float:
        if self.position == "LONG":
            return (exit_price - self.entry_price) * self.qty
        elif self.position == "SHORT":
            return (self.entry_price - exit_price) * self.qty
        return 0.0

    def _reset(self):
        self.position    = None
        self.entry_price = None
        self.sl_price    = None
        self.tp_price    = None
        self.qty         = None

    def status(self):
        """Affiche le statut de la position en cours."""
        if self.position is None:
            logger.info("📊 Aucune position ouverte")
        else:
            price = self.get_current_price()
            pnl   = self._calc_pnl(price)
            logger.info(
                f"📊 Position {self.position} | "
                f"Entrée={self.entry_price:.2f} Prix actuel={price:.2f} "
                f"PnL={pnl:+.2f} USDC | SL={self.sl_price:.2f} TP={self.tp_price:.2f}"
            )
