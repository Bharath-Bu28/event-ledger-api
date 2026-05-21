from fastapi.testclient import TestClient

from app.main import app

client = TestClient(app)


def test_create_event():
    payload = {
        "eventId": "test-evt-001",
        "accountId": "test-acct-001",
        "type": "CREDIT",
        "amount": 100,
        "currency": "USD",
        "eventTimestamp": "2026-05-15T10:00:00Z",
        "metadata": {"source": "test"},
    }

    response = client.post("/events", json=payload)

    assert response.status_code in [200, 201]
    assert response.json()["eventId"] == "test-evt-001"


def test_idempotency_duplicate_event():
    payload = {
        "eventId": "test-evt-duplicate",
        "accountId": "test-acct-dup",
        "type": "CREDIT",
        "amount": 100,
        "currency": "USD",
        "eventTimestamp": "2026-05-15T10:00:00Z",
    }

    first = client.post("/events", json=payload)
    second = client.post("/events", json=payload)

    assert first.status_code in [200, 201]
    assert second.status_code == 200

    balance = client.get("/accounts/test-acct-dup/balance")

    assert balance.json()["balance"] == "100.00"


def test_out_of_order_event_listing():
    event_late = {
        "eventId": "test-evt-late",
        "accountId": "test-acct-order",
        "type": "CREDIT",
        "amount": 200,
        "currency": "USD",
        "eventTimestamp": "2026-05-15T12:00:00Z",
    }

    event_early = {
        "eventId": "test-evt-early",
        "accountId": "test-acct-order",
        "type": "DEBIT",
        "amount": 50,
        "currency": "USD",
        "eventTimestamp": "2026-05-15T09:00:00Z",
    }

    client.post("/events", json=event_late)
    client.post("/events", json=event_early)

    response = client.get("/events?account=test-acct-order")
    data = response.json()

    assert data[0]["eventId"] == "test-evt-early"
    assert data[1]["eventId"] == "test-evt-late"


def test_balance_computation():
    client.post(
        "/events",
        json={
            "eventId": "test-balance-credit",
            "accountId": "test-acct-balance",
            "type": "CREDIT",
            "amount": 300,
            "currency": "USD",
            "eventTimestamp": "2026-05-15T10:00:00Z",
        },
    )

    client.post(
        "/events",
        json={
            "eventId": "test-balance-debit",
            "accountId": "test-acct-balance",
            "type": "DEBIT",
            "amount": 75,
            "currency": "USD",
            "eventTimestamp": "2026-05-15T11:00:00Z",
        },
    )

    response = client.get("/accounts/test-acct-balance/balance")

    assert response.json()["balance"] == "225.00"


def test_invalid_negative_amount():
    payload = {
        "eventId": "bad-evt-001",
        "accountId": "bad-acct",
        "type": "CREDIT",
        "amount": -10,
        "currency": "USD",
        "eventTimestamp": "2026-05-15T10:00:00Z",
    }

    response = client.post("/events", json=payload)

    assert response.status_code == 422


def test_invalid_zero_amount():
    payload = {
        "eventId": "bad-evt-zero",
        "accountId": "bad-acct",
        "type": "CREDIT",
        "amount": 0,
        "currency": "USD",
        "eventTimestamp": "2026-05-15T10:00:00Z",
    }

    response = client.post("/events", json=payload)

    assert response.status_code == 422


def test_invalid_event_type():
    payload = {
        "eventId": "bad-evt-002",
        "accountId": "bad-acct",
        "type": "TRANSFER",
        "amount": 100,
        "currency": "USD",
        "eventTimestamp": "2026-05-15T10:00:00Z",
    }

    response = client.post("/events", json=payload)

    assert response.status_code == 422


def test_missing_required_field():
    payload = {
        "eventId": "bad-evt-003",
        "type": "CREDIT",
        "amount": 100,
        "currency": "USD",
        "eventTimestamp": "2026-05-15T10:00:00Z",
    }

    response = client.post("/events", json=payload)

    assert response.status_code == 422


def test_get_event_by_id():
    payload = {
        "eventId": "test-get-event",
        "accountId": "test-acct-get",
        "type": "CREDIT",
        "amount": 40,
        "currency": "USD",
        "eventTimestamp": "2026-05-15T10:00:00Z",
    }

    client.post("/events", json=payload)

    response = client.get("/events/test-get-event")

    assert response.status_code == 200
    assert response.json()["eventId"] == "test-get-event"


def test_get_missing_event_returns_404():
    response = client.get("/events/does-not-exist")

    assert response.status_code == 404


def test_event_listing_pagination():
    account_id = "test-acct-pagination"

    for i in range(5):
        payload = {
            "eventId": f"test-page-event-{i}",
            "accountId": account_id,
            "type": "CREDIT",
            "amount": 10,
            "currency": "USD",
            "eventTimestamp": f"2026-05-15T10:0{i}:00Z",
        }

        client.post("/events", json=payload)

    response = client.get(f"/events?account={account_id}&limit=2&offset=0")
    data = response.json()

    assert response.status_code == 200
    assert len(data) == 2
    assert data[0]["eventId"] == "test-page-event-0"
    assert data[1]["eventId"] == "test-page-event-1"