"""Telegram webhook: POST /telegram/webhook (services/telegram.py).

Telegram har so'rovda X-Telegram-Bot-Api-Secret-Token sarlavhasini yuboradi (setWebhook'da berilgan): mos kelmasa — 403.
Javob darhol (200): xabarlar fon vazifasi bilan yuboriladi, aks holda Telegram so'rovni qayta yuborardi.
"""
import hmac

from flask import Blueprint, abort, current_app, jsonify, request

from ..services import telegram as tg

bp = Blueprint("telegram", __name__, url_prefix="/telegram")


@bp.post("/webhook")
def webhook():
    if not tg.configured():
        abort(404)
    got = request.headers.get("X-Telegram-Bot-Api-Secret-Token", "")
    if not hmac.compare_digest(got.encode(), tg.webhook_secret().encode()):
        abort(403)
    update = request.get_json(silent=True)
    if isinstance(update, dict):
        try:
            tg.handle(update)
        except Exception:                                    # noqa: BLE001 — Telegram buzuq xabarni qayta-qayta yubormasin
            current_app.logger.exception("telegram update")
    return jsonify(ok=True)
