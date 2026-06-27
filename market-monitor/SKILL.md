---
name: market-monitor
description: "Monitor de mercados en tiempo real con señales de trading. Analiza precios de acciones, crypto y forex. Detecta señales de COMPRA/VENTA usando RSI, MACD, Bollinger Bands y EMA cross. Integra alertas de TradingView via webhook. Envía notificaciones a Telegram, Discord o email. Use when: monitorear mercados, analizar estrategias de trading, recibir alertas de compra/venta, integrar con TradingView."
homepage: https://github.com/aidesingsms/aidesing-skills
metadata: { "openclaw": { "emoji": "📈", "requires": { "bins": ["python3", "pip"] } } }
---

# Market Monitor — Trading Alerts

Monitor de mercados en tiempo real que analiza precios y genera señales de compra/venta usando indicadores técnicos. Integra con TradingView via webhooks y envía notificaciones a Telegram, Discord o email.

## When to Use

✅ **USA esta skill cuando:**

- "Monitorear el precio de AAPL/BTC/ETH en tiempo real"
- "Avisarme cuando RSI de TSLA esté en oversold"
- "Configurar alertas de TradingView para mi estrategia"
- "Analizar si hay señal de compra o venta en este momento"
- "Recibir notificaciones de trading en Telegram"
- "Revisar mis estrategias de trading view y darme señales"

## When NOT to Use

❌ **NO uses esta skill cuando:**

- Necesitas ejecutar órdenes de compra/venta reales → usa la API de tu broker
- Análisis fundamental de empresas → usa otras fuentes financieras
- Backtesting histórico extenso → usa `backtrader` o `zipline`

---

## Instalación Rápida

```bash
# 1. Instalar dependencias
cd market-monitor
pip install -r requirements.txt

# 2. Copiar y configurar
cp config.example.json config.json
# Editar config.json con tus tokens y watchlist

# 3. Ejecutar
python monitor.py
```

---

## Configuración

### `config.json` — Estructura principal

```json
{
  "watchlist": {
    "stocks": ["AAPL", "TSLA", "NVDA", "SPY"],
    "crypto": ["BTC/USDT", "ETH/USDT"],
    "forex": ["EURUSD=X", "GBPUSD=X"]
  },
  "intervals": {
    "check_every_seconds": 60,
    "candle_timeframe": "5m",
    "history_periods": 100
  },
  "strategies": { ... },
  "notifications": { ... },
  "tradingview_webhook": { ... }
}
```

### Timeframes disponibles
| Código | Descripción |
|--------|-------------|
| `1m`   | 1 minuto    |
| `5m`   | 5 minutos   |
| `15m`  | 15 minutos  |
| `1h`   | 1 hora      |
| `1d`   | 1 día       |

---

## Notificaciones — Telegram (Recomendado)

### Paso 1: Crear bot de Telegram
```
1. Abrir Telegram → buscar @BotFather
2. Enviar: /newbot
3. Elegir nombre y username para el bot
4. Copiar el TOKEN que BotFather te da
```

### Paso 2: Obtener tu Chat ID
```bash
# Método rápido — visita en tu navegador:
# https://api.telegram.org/bot<TU_TOKEN>/getUpdates
# Después de enviarle un mensaje a tu bot, verás tu chat_id en la respuesta
```

### Paso 3: Configurar en config.json
```json
"notifications": {
  "telegram": {
    "enabled": true,
    "bot_token": "1234567890:ABCdefGHIjklMNOpqrsTUVwxyz",
    "chat_id": "123456789"
  }
}
```

### Ejemplo de alerta recibida en Telegram
```
🟢 SEÑAL BUY — BTC/USDT
💰 Precio: $67,420.50
⏱ Timeframe: 5m
📅 2024-01-15 14:32:10

Estrategias activadas:
📈 [RSI] RSI cruzó zona oversold (31.2)
📈 [MACD] MACD histograma cruzó al alza
📈 [EMA Cross] EMA rápida cruzó hacia arriba de EMA lenta
```

---

## Notificaciones — Discord

```json
"notifications": {
  "discord": {
    "enabled": true,
    "webhook_url": "https://discord.com/api/webhooks/xxx/yyy"
  }
}
```

**Crear webhook en Discord:**
```
Canal → Configuración → Integraciones → Webhooks → Nuevo Webhook → Copiar URL
```

---

## Integración con TradingView

TradingView puede enviar alertas a tu servidor cuando una estrategia genera señal.

### Paso 1: Exponer el servidor (si es local)

```bash
# Opción A: ngrok (para desarrollo/testing)
ngrok http 5000
# Copia la URL https://xxxx.ngrok.io

# Opción B: servidor VPS/cloud (producción)
# Usa tu IP pública directamente
```

### Paso 2: Configurar en TradingView

```
1. Abre tu gráfico con la estrategia activa
2. Click derecho en señal → "Add Alert" (o usa el botón de alarma)
3. Condition: selecciona tu indicador/estrategia
4. Alert actions → Webhook URL:
   http://TU_IP:5000/webhook  (o la URL de ngrok)
5. Message (JSON):
```

```json
{
  "token": "TU_SECRET_TOKEN",
  "symbol": "{{ticker}}",
  "action": "BUY",
  "price": "{{close}}",
  "strategy": "Mi Estrategia RSI",
  "message": "{{strategy.order.comment}}"
}
```

Para alertas de VENTA, crear una segunda alerta con `"action": "SELL"`.

### Paso 3: Iniciar servidor webhook

```bash
python monitor.py --webhook
# O junto con el monitor local:
python monitor.py  # el webhook se inicia automáticamente si está enabled
```

---

## Estrategias Incluidas

### RSI (Relative Strength Index)
```json
"rsi": {
  "enabled": true,
  "period": 14,
  "oversold": 30,    // BUY cuando RSI cruza hacia arriba de 30
  "overbought": 70   // SELL cuando RSI cruza hacia abajo de 70
}
```

### MACD
```json
"macd": {
  "enabled": true,
  "fast": 12,
  "slow": 26,
  "signal": 9
  // BUY: histograma cruza 0 al alza
  // SELL: histograma cruza 0 a la baja
}
```

### Bollinger Bands
```json
"bollinger_bands": {
  "enabled": true,
  "period": 20,
  "std_dev": 2.0
  // BUY: precio toca banda inferior
  // SELL: precio toca banda superior
}
```

### EMA Cross
```json
"ema_cross": {
  "enabled": true,
  "fast_ema": 9,
  "slow_ema": 21
  // BUY: EMA 9 cruza sobre EMA 21
  // SELL: EMA 9 cruza bajo EMA 21
}
```

### Volume Spike
```json
"volume_spike": {
  "enabled": true,
  "multiplier": 2.0
  // Alerta cuando el volumen supera 2x el promedio de 20 velas
}
```

---

## Comandos de Uso

### Monitor continuo (con config)
```bash
python monitor.py
python monitor.py --config mi-config.json
```

### Análisis rápido sin config (un símbolo)
```bash
# Acciones
python monitor.py --symbol AAPL
python monitor.py --symbol TSLA

# Crypto (formato: BASE/QUOTE)
python monitor.py --symbol BTC/USDT
python monitor.py --symbol ETH/USDT

# Forex
python monitor.py --symbol EURUSD=X
```

### Solo servidor TradingView webhook
```bash
python monitor.py --webhook
```

### Output esperado
```
────────────────────────────────────────────────────
  Scan at 2024-01-15 14:32:10
────────────────────────────────────────────────────
[14:32:11] AAPL         $  182.4500  — sin señal
[14:32:12] TSLA         $  215.3200  ▲ BUY (3 señales: 3B/0S)
  + [RSI] RSI cruzó zona oversold (28.5)
  + [MACD] MACD histograma cruzó al alza
  + [EMA Cross] EMA rápida cruzó hacia arriba de EMA lenta
[14:32:13] BTC/USDT     $67,420.5000  — sin señal
```

---

## Control de Alertas

```json
"alerts": {
  "min_signal_strength": 2,   // Mínimo de estrategias que deben coincidir
  "cooldown_minutes": 30      // Tiempo entre alertas del mismo símbolo
}
```

- `min_signal_strength: 1` → cualquier señal dispara alerta
- `min_signal_strength: 2` → al menos 2 estrategias deben coincidir
- `min_signal_strength: 3` → mayor confluencia = menos falsos positivos

---

## Ejecución en Producción (como servicio)

### systemd (Linux)
```ini
# /etc/systemd/system/market-monitor.service
[Unit]
Description=Market Monitor Trading Alerts
After=network.target

[Service]
Type=simple
User=ubuntu
WorkingDirectory=/home/ubuntu/market-monitor
ExecStart=/usr/bin/python3 monitor.py --config config.json
Restart=always
RestartSec=10

[Install]
WantedBy=multi-user.target
```

```bash
sudo systemctl enable market-monitor
sudo systemctl start market-monitor
sudo journalctl -fu market-monitor
```

### Docker
```dockerfile
FROM python:3.12-slim
WORKDIR /app
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt
COPY . .
EXPOSE 5000
CMD ["python", "monitor.py"]
```

```bash
docker build -t market-monitor .
docker run -d \
  -v $(pwd)/config.json:/app/config.json \
  -p 5000:5000 \
  --name market-monitor \
  market-monitor
```

---

## Fuentes de Datos

| Mercado | Fuente | Gratis | API Key |
|---------|--------|--------|---------|
| Acciones (US) | Yahoo Finance (`yfinance`) | Sí | No |
| Crypto | Binance (`ccxt`) | Sí | No (datos públicos) |
| Forex | Yahoo Finance (`EURUSD=X`) | Sí | No |
| Acciones (premium) | Alpha Vantage | Tier gratis | Sí (gratis) |

---

## Arquitectura

```
market-monitor/
├── monitor.py          # Script principal — loop de monitoreo
├── indicators.py       # RSI, MACD, Bollinger, EMA, Volume
├── notifier.py         # Telegram, Discord, Email
├── webhook_server.py   # Receptor de alertas TradingView (Flask)
├── config.json         # Tu configuración (no commitear)
├── config.example.json # Plantilla de configuración
└── requirements.txt    # Dependencias Python
```

```
Flujo:
  yfinance/Binance ──→ indicators.py ──→ señales
                                          │
                                          ▼
  TradingView webhook ──────────────→ notifier.py ──→ Telegram
                                                  ──→ Discord
                                                  ──→ Email
```
