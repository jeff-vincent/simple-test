"""Thin Redis wrapper — just the bits we need for the event queue."""

import json
import redis as _redis

from config import settings

_client = None


def _get():
    global _client
    if _client is None:
        if not settings.REDIS_URL:
            return None
        _client = _redis.from_url(settings.REDIS_URL, decode_responses=True)
    return _client


def publish_order_event(order_id: str, product: str, qty: int):
    r = _get()
    if r is None:
        return
    r.lpush(
        "order_events",
        json.dumps(
            {"order_id": order_id, "product": product, "quantity": qty}
        ),
    )


def publish_order_cancelled(order_id: str, product: str, qty: int):
    """Compensating event: negative quantity restores stock in inventory."""
    r = _get()
    if r is None:
        return
    r.lpush(
        "order_events",
        json.dumps(
            {
                "order_id": order_id,
                "product": product,
                "quantity": -qty,
                "type": "order_cancelled",
            }
        ),
    )


def queue_ok() -> str:
    r = _get()
    if r is None:
        return "not configured (REDIS_URL unset)"
    try:
        r.ping()
        return "connected"
    except Exception as exc:
        return f"error: {exc}"
