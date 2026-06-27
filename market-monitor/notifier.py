"""Notification adapters for market alerts."""
import smtplib
import logging
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart
from datetime import datetime

import requests

logger = logging.getLogger(__name__)


def _format_message(symbol: str, price: float, signals: list[dict], timeframe: str) -> str:
    buy_signals = [s for s in signals if s["action"] == "BUY"]
    sell_signals = [s for s in signals if s["action"] == "SELL"]
    dominant = "BUY" if len(buy_signals) >= len(sell_signals) else "SELL"
    emoji = "🟢" if dominant == "BUY" else "🔴"

    lines = [
        f"{emoji} *SEÑAL {dominant}* — {symbol}",
        f"💰 Precio: `${price:,.4f}`",
        f"⏱ Timeframe: {timeframe}",
        f"📅 {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}",
        "",
        "*Estrategias activadas:*",
    ]
    for s in signals:
        icon = "📈" if s["action"] == "BUY" else "📉"
        lines.append(f"{icon} [{s['strategy']}] {s['reason']}")

    return "\n".join(lines)


def send_telegram(token: str, chat_id: str, symbol: str, price: float,
                  signals: list[dict], timeframe: str) -> bool:
    text = _format_message(symbol, price, signals, timeframe)
    url = f"https://api.telegram.org/bot{token}/sendMessage"
    payload = {"chat_id": chat_id, "text": text, "parse_mode": "Markdown"}
    try:
        resp = requests.post(url, json=payload, timeout=10)
        resp.raise_for_status()
        return True
    except Exception as exc:
        logger.error("Telegram error: %s", exc)
        return False


def send_discord(webhook_url: str, symbol: str, price: float,
                 signals: list[dict], timeframe: str) -> bool:
    text = _format_message(symbol, price, signals, timeframe)
    buy_signals = [s for s in signals if s["action"] == "BUY"]
    color = 0x00FF00 if len(buy_signals) >= len(signals) / 2 else 0xFF0000
    payload = {
        "embeds": [{
            "title": f"Market Alert — {symbol}",
            "description": text.replace("*", "**").replace("`", "`"),
            "color": color,
        }]
    }
    try:
        resp = requests.post(webhook_url, json=payload, timeout=10)
        resp.raise_for_status()
        return True
    except Exception as exc:
        logger.error("Discord error: %s", exc)
        return False


def send_email(cfg: dict, symbol: str, price: float,
               signals: list[dict], timeframe: str) -> bool:
    text = _format_message(symbol, price, signals, timeframe).replace("*", "").replace("`", "")
    msg = MIMEMultipart("alternative")
    msg["Subject"] = f"[Market Alert] {symbol} — {signals[0]['action'] if signals else 'UPDATE'}"
    msg["From"] = cfg["sender"]
    msg["To"] = ", ".join(cfg["recipients"])
    msg.attach(MIMEText(text, "plain"))
    try:
        with smtplib.SMTP(cfg["smtp_host"], cfg["smtp_port"]) as server:
            server.starttls()
            server.login(cfg["sender"], cfg["password"])
            server.sendmail(cfg["sender"], cfg["recipients"], msg.as_string())
        return True
    except Exception as exc:
        logger.error("Email error: %s", exc)
        return False


def dispatch(notif_cfg: dict, symbol: str, price: float,
             signals: list[dict], timeframe: str = "5m") -> None:
    tg = notif_cfg.get("telegram", {})
    if tg.get("enabled"):
        ok = send_telegram(tg["bot_token"], tg["chat_id"], symbol, price, signals, timeframe)
        logger.info("Telegram %s", "OK" if ok else "FAILED")

    dc = notif_cfg.get("discord", {})
    if dc.get("enabled"):
        ok = send_discord(dc["webhook_url"], symbol, price, signals, timeframe)
        logger.info("Discord %s", "OK" if ok else "FAILED")

    em = notif_cfg.get("email", {})
    if em.get("enabled"):
        ok = send_email(em, symbol, price, signals, timeframe)
        logger.info("Email %s", "OK" if ok else "FAILED")
