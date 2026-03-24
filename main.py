"""
Bot de trading BTC/USDC — Binance Spot Testnet
Stratégie : EMA200 + RSI + Bollinger Bands — Scalping 3m — Levier x10
"""
import time
import sys
from loguru import logger

from config     import TIMEFRAME, MODE
from exchange   import get_exchange, test_connection
from indicators import calculate_indicators, get_signal
from trader     import Trader


# ── Configuration des logs ────────────────────────────────────────────
logger.remove()
logger.add(
    sys.stdout,
    format="<green>{time:YYYY-MM-DD HH:mm:ss}</green> | <level>{level: <8}</level> | {message}",
    level="INFO",
    colorize=True,
)
logger.add(
    "logs/bot.log",
    rotation="10 MB",
    retention="30 days",
    level="DEBUG",
    format="{time:YYYY-MM-DD HH:mm:ss} | {level: <8} | {message}",
)


# ── Boucle principale ─────────────────────────────────────────────────

def run_bot():
    logger.info("=" * 55)
    logger.info("   🤖 BOT DE TRADING BTC/USDC — DÉMARRAGE")
    logger.info(f"   Mode     : {MODE.upper()}")
    logger.info(f"   Timeframe: {TIMEFRAME}")
    logger.info("=" * 55)

    # Connexion à l'exchange
    exchange = get_exchange()
    if not test_connection(exchange):
        logger.error("Impossible de se connecter. Vérifiez vos clés API dans .env")
        sys.exit(1)

    trader = Trader(exchange)

    # Intervalle en secondes selon la timeframe
    interval_map = {"1m": 60, "3m": 180, "5m": 300, "15m": 900}
    interval = interval_map.get(TIMEFRAME, 180)

    logger.info(f"⏱️  Vérification toutes les {interval}s ({TIMEFRAME})")
    logger.info("Appuyez sur Ctrl+C pour arrêter.\n")

    while True:
        try:
            # 1. Récupération des bougies
            df = trader.fetch_ohlcv(TIMEFRAME, limit=300)
            if df.empty:
                logger.warning("Données vides, on réessaie au prochain cycle.")
                time.sleep(interval)
                continue

            # 2. Calcul des indicateurs
            df = calculate_indicators(df)

            # 3. Vérification SL/TP en cours
            trader.check_sl_tp()

            # 4. Lecture du signal
            signal = get_signal(df)

            # 5. Action selon le signal
            if signal != "NONE":
                if trader.position is None:
                    trader.open_position(signal)
                elif trader.position != signal:
                    # Signal inverse : fermer et retourner
                    logger.info(f"🔄 Signal inverse ({signal}), fermeture de la position actuelle.")
                    trader.close_position("signal inverse")
                    trader.open_position(signal)
            else:
                logger.debug("Pas de signal — en attente...")

            # 6. Affichage du statut toutes les 5 itérations
            if not hasattr(run_bot, "_tick"):
                run_bot._tick = 0
            run_bot._tick += 1
            if run_bot._tick % 5 == 0:
                trader.status()

            time.sleep(interval)

        except KeyboardInterrupt:
            logger.info("\n⛔ Arrêt demandé par l'utilisateur.")
            if trader.position:
                logger.info("Fermeture de la position ouverte avant d'arrêter...")
                trader.close_position("arrêt manuel")
            logger.info("Bot arrêté. À bientôt ! 👋")
            break

        except Exception as e:
            logger.error(f"Erreur inattendue : {e}")
            logger.info(f"Pause de {interval}s avant de réessayer...")
            time.sleep(interval)


if __name__ == "__main__":
    import os
    os.makedirs("logs", exist_ok=True)
    run_bot()
