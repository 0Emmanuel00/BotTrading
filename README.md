# 🤖 Bot de Trading BTC/USDC — Binance Spot Testnet

## Stratégie
- **Paire** : BTC/USDC (Spot Margin Isolé)
- **Timeframe** : 3 minutes
- **Indicateurs** : EMA200 + RSI(14) + Bollinger Bands(20)
- **Levier** : x10
- **Risk/Reward** : SL 1% / TP 2%

### Signaux
| Signal | Condition |
|--------|-----------|
| LONG   | Prix > EMA200 + RSI < 35 + Prix ≤ BB inférieure |
| SHORT  | Prix < EMA200 + RSI > 65 + Prix ≥ BB supérieure |

---

## 🚀 Installation

### 1. Prérequis
- Python 3.12
- pip

### 2. Cloner / copier le projet
```bash
cd btc_trading_bot
```

### 3. Installer les dépendances
```bash
pip install -r requirements.txt
```

### 4. Obtenir des clés API Testnet
1. Va sur https://testnet.binance.vision/
2. Connecte-toi avec GitHub
3. Génère une paire de clés API
4. Copie les clés

### 5. Configurer le fichier .env
```bash
cp .env.example .env
# Édite .env et colle tes clés API testnet
```

### 6. Lancer le bot
```bash
python main.py
```

---

## 🖥️ Déploiement sur VPS OVH

### 1. Se connecter au VPS
```bash
ssh user@ton-ip-ovh
```

### 2. Installer Python 3.12
```bash
sudo apt update && sudo apt install python3.12 python3-pip -y
```

### 3. Copier le projet
```bash
scp -r btc_trading_bot/ user@ton-ip-ovh:~/
```

### 4. Installer les dépendances
```bash
pip3 install -r requirements.txt --break-system-packages
```

### 5. Lancer en arrière-plan avec screen ou nohup
```bash
# Avec screen (recommandé)
screen -S trading_bot
python3 main.py
# Ctrl+A puis D pour détacher

# Ou avec nohup
nohup python3 main.py > logs/nohup.log 2>&1 &
```

### 6. Vérifier les logs
```bash
tail -f logs/bot.log
```

---

## 📁 Structure du projet
```
btc_trading_bot/
├── main.py          # Point d'entrée — boucle principale
├── config.py        # Tous les paramètres
├── exchange.py      # Connexion Binance
├── indicators.py    # EMA200, RSI, Bollinger Bands
├── trader.py        # Gestion des ordres et du risque
├── requirements.txt
├── .env.example     # Template de configuration
└── logs/            # Logs générés automatiquement
```

---

## ⚠️ Avertissement
Ce bot est fourni à des fins éducatives. Le trading avec levier comporte des risques importants de perte en capital. Teste toujours en mode testnet avant de passer en live.
