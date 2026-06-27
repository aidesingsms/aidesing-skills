"""
TradingView webhook receiver.

In TradingView, configure your alert's webhook URL to:
  http://YOUR_SERVER_IP:5000/webhook

Alert message format (JSON):
  {
    "token": "YOUR_SECRET_TOKEN",
    "symbol": "BINANCE:BTCUSDT",
    "action": "BUY",
    "price": "{{close}}",
    "strategy": "My Strategy Name",
    "message": "{{strategy.order.comment}}"
  }
"""
import hashlib
import logging

from flask import Flask, request, jsonify

import notifier

logger = logging.getLogger(__name__)
app = Flask(__name__)
_config: dict = {}


def _verify_token(token: str) -> bool:
    expected = _config.get("tradingview_webhook", {}).get("secret_token", "")
    if not expected:
        return True  # no token configured = accept all
    return hashlib.sha256(token.encode()).hexdigest() == \
           hashlib.sha256(expected.encode()).hexdigest()


@app.route("/health", methods=["GET"])
def health():
    return jsonify({"status": "ok"})


@app.route("/webhook", methods=["POST"])
def receive_alert():
    data = request.get_json(silent=True)
    if not data:
        return jsonify({"error": "Invalid JSON"}), 400

    token = data.get("token", "")
    if not _verify_token(token):
        logger.warning("Webhook received with invalid token")
        return jsonify({"error": "Unauthorized"}), 401

    symbol = data.get("symbol", "UNKNOWN").replace("BINANCE:", "").replace("NASDAQ:", "")
    action = data.get("action", "").upper()
    price_raw = data.get("price", "0")
    strategy = data.get("strategy", "TradingView Alert")
    message = data.get("message", "")

    try:
        price = float(str(price_raw).replace(",", ""))
    except ValueError:
        price = 0.0

    if action not in ("BUY", "SELL"):
        return jsonify({"error": f"Unknown action: {action}"}), 400

    signals = [{
        "strategy": strategy,
        "action": action,
        "reason": message or f"TradingView alert: {action}",
    }]

    logger.info("TradingView alert: %s %s @ $%.4f", action, symbol, price)
    notifier.dispatch(_config.get("notifications", {}), symbol, price, signals, "TV Alert")

    return jsonify({"status": "dispatched", "symbol": symbol, "action": action})


def start_webhook_server(config: dict) -> None:
    global _config
    _config = config
    port = config.get("tradingview_webhook", {}).get("port", 5000)
    logger.info("TradingView webhook listening on http://0.0.0.0:%d/webhook", port)
    app.run(host="0.0.0.0", port=port, debug=False)
