import ccxt
from loguru import logger
from config import API_KEY, API_SECRET, MODE


def get_exchange() -> ccxt.binance:
    if MODE == "testnet":
        exchange = ccxt.binance({
            "apiKey":  API_KEY,
            "secret":  API_SECRET,
            "options": {
                "defaultType":             "spot",
                "fetchCurrencies":         False,
                "adjustForTimeDifference": True,
            },
        })
        exchange.urls["api"]["public"]  = "https://testnet.binance.vision/api/v3"
        exchange.urls["api"]["private"] = "https://testnet.binance.vision/api/v3"
        # Neutralise les appels Margin qui pointent vers api.binance.com
        exchange.sapiGetMarginAllPairs         = lambda *a, **kw: []
        exchange.sapiGetMarginIsolatedAllPairs = lambda *a, **kw: []
        logger.info("🧪 Mode TESTNET activé — aucun capital réel utilisé")
    else:
        exchange = ccxt.binance({
            "apiKey":  API_KEY,
            "secret":  API_SECRET,
            "options": {"defaultType": "spot"},
        })
        logger.warning("⚠️  Mode LIVE activé — capital réel en jeu !")

    return exchange


def test_connection(exchange: ccxt.binance) -> bool:
    try:
        logger.info("Chargement des marchés testnet...")
        exchange.load_markets()
        logger.info("✅ Marchés chargés avec succès")

        logger.info("Vérification des clés API...")
        balance = exchange.fetch_balance()
        usdc = balance.get("USDC", {}).get("free", 0)
        btc  = balance.get("BTC",  {}).get("free", 0)
        logger.info(f"✅ Connexion OK — Solde USDC: {usdc:.2f} | BTC: {btc:.6f}")
        return True
    except Exception as e:
        logger.error(f"❌ Erreur de connexion : {e}")
        return False
