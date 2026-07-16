import pytest

from payment_webhook import (
    WebhookDeliveryError,
    handle_payment_webhook,
    parse_webhook_payload,
)


def test_parse_webhook_payload_valid():
    payload = parse_webhook_payload(
        {"event_type": "payment.succeeded", "payment_id": "pay_1", "amount": 500}
    )
    assert payload == {
        "event_type": "payment.succeeded",
        "payment_id": "pay_1",
        "amount": 500,
    }


def test_parse_webhook_payload_defaults_amount():
    payload = parse_webhook_payload({"event_type": "payment.succeeded", "payment_id": "pay_1"})
    assert payload["amount"] == 0


def test_parse_webhook_payload_missing_fields_raises():
    with pytest.raises(ValueError):
        parse_webhook_payload({"event_type": "payment.succeeded"})


def test_handle_payment_webhook_success():
    result = handle_payment_webhook(
        {"event_type": "payment.succeeded", "payment_id": "pay_1", "amount": 500}
    )
    assert result is True


def test_handle_payment_webhook_retries_then_succeeds(monkeypatch):
    calls = {"count": 0}

    def flaky_dispatch(payload):
        calls["count"] += 1
        if calls["count"] < 2:
            raise WebhookDeliveryError("temporary failure")
        return True

    monkeypatch.setattr("payment_webhook._dispatch_event", flaky_dispatch)

    result = handle_payment_webhook(
        {"event_type": "payment.succeeded", "payment_id": "pay_1"}, max_retries=3
    )
    assert result is True
    assert calls["count"] == 2


def test_handle_payment_webhook_exhausts_retries():
    def always_fails(payload):
        raise WebhookDeliveryError("permanent failure")

    import payment_webhook as module

    original = module._dispatch_event
    module._dispatch_event = always_fails
    try:
        with pytest.raises(WebhookDeliveryError):
            handle_payment_webhook(
                {"event_type": "payment.succeeded", "payment_id": "pay_1"}, max_retries=2
            )
    finally:
        module._dispatch_event = original
