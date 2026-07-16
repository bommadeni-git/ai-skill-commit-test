"""Payment webhook handler."""

from __future__ import annotations


class WebhookDeliveryError(Exception):
    """Raised when a webhook payload cannot be delivered."""


def parse_webhook_payload(raw_body: dict) -> dict:
    """Validate and normalize an inbound payment webhook payload."""
    if "event_type" not in raw_body or "payment_id" not in raw_body:
        raise ValueError("payload missing required fields: event_type, payment_id")
    return {
        "event_type": raw_body["event_type"],
        "payment_id": raw_body["payment_id"],
        "amount": raw_body.get("amount", 0),
    }


def handle_payment_webhook(raw_body: dict, max_retries: int = 3) -> bool:
    """Process a payment webhook payload, retrying transient failures."""
    payload = parse_webhook_payload(raw_body)
    attempts = 0
    while attempts < max_retries:
        attempts += 1
        try:
            return _dispatch_event(payload)
        except WebhookDeliveryError:
            if attempts >= max_retries:
                raise
    return False


def _dispatch_event(payload: dict) -> bool:
    return True
