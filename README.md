# Event Ledger API

A FastAPI-based Event Ledger API for handling financial transaction events.

This project supports:

- Event ingestion
- Duplicate event protection (idempotency)
- Out-of-order event handling
- Event retrieval
- Account balance computation
- Validation and error handling
- Automated testing

---

# Tech Stack

- Python
- FastAPI
- SQLite
- SQLAlchemy
- Pytest

---

# Project Structure

```text
event-ledger-api/
├── app/
│   ├── __init__.py
│   ├── main.py
│   ├── database.py
│   ├── models.py
│   └── schemas.py
│
├── tests/
│   ├── __init__.py
│   └── test_events.py
│
├── requirements.txt
└── README.md
```

---

# Setup Instructions

## 1. Clone Repository

```bash
git clone <repository_url>
cd event-ledger-api
```

---

## 2. Create Virtual Environment

```bash
python3 -m venv .venv
```

---

## 3. Activate Virtual Environment

### macOS/Linux

```bash
source .venv/bin/activate
```

### Windows

```bash
.venv\Scripts\activate
```

---

## 4. Install Dependencies

```bash
pip install -r requirements.txt
```

---

# Running the Application

Start the FastAPI server:

```bash
uvicorn app.main:app --reload
```

Application URL:

```text
http://127.0.0.1:8000
```

Swagger/OpenAPI Documentation:

```text
http://127.0.0.1:8000/docs
```

---

# Running Automated Tests

Run all automated tests:

```bash
python -m pytest
```

Expected Output:

```text
===================== test session starts =====================

11 passed
```

The automated tests validate:

- Event creation
- Duplicate event handling (idempotency)
- Out-of-order event ordering
- Balance computation
- Invalid event validation
- Negative amount validation
- Missing required fields
- Event retrieval
- 404 handling

---

# API Endpoints

| Method | Endpoint | Description |
|---|---|---|
| POST | /events | Submit a transaction event |
| GET | /events/{event_id} | Retrieve a single event |
| GET | /events?account={accountId} | List account events ordered by timestamp |
| GET | /accounts/{accountId}/balance | Get computed account balance |

---

# Example Event Payload

```json
{
  "eventId": "evt-001",
  "accountId": "acct-123",
  "type": "CREDIT",
  "amount": 150.00,
  "currency": "USD",
  "eventTimestamp": "2026-05-15T14:02:11Z",
  "metadata": {
    "source": "mainframe-batch",
    "batchId": "B-9042"
  }
}
```

---

# Manual API Testing

Start the application:

```bash
uvicorn app.main:app --reload
```

Open Swagger UI:

```text
http://127.0.0.1:8000/docs
```

Swagger UI allows testing all API endpoints directly from the browser.

---

## Test 1: Create Credit Event

Endpoint:

```text
POST /events
```

Payload:

```json
{
  "eventId": "evt-001",
  "accountId": "acct-123",
  "type": "CREDIT",
  "amount": 150,
  "currency": "USD",
  "eventTimestamp": "2026-05-15T14:02:11Z",
  "metadata": {
    "source": "mainframe-batch"
  }
}
```

Expected Result:

- HTTP `201 Created`
- Event saved successfully

---

## Test 2: Duplicate Event (Idempotency)

Submit the exact same payload again.

Expected Result:

- HTTP `200 OK`
- No duplicate event inserted
- Balance remains unchanged

---

## Test 3: Create Debit Event

Payload:

```json
{
  "eventId": "evt-002",
  "accountId": "acct-123",
  "type": "DEBIT",
  "amount": 50,
  "currency": "USD",
  "eventTimestamp": "2026-05-15T15:00:00Z",
  "metadata": {
    "source": "atm"
  }
}
```

Expected Balance:

```text
100.00
```

---

## Test 4: Out-of-Order Event Arrival

Submit an older event after newer events.

Payload:

```json
{
  "eventId": "evt-000",
  "accountId": "acct-123",
  "type": "CREDIT",
  "amount": 25,
  "currency": "USD",
  "eventTimestamp": "2026-05-15T10:00:00Z",
  "metadata": {
    "source": "old-batch"
  }
}
```

Retrieve Events:

```text
GET /events?account=acct-123
```

Expected Order:

```text
evt-000
evt-001
evt-002
```

Expected Balance:

```text
125.00
```

---

## Test 5: Retrieve Account Balance

Endpoint:

```text
GET /accounts/acct-123/balance
```

Expected Response:

```json
{
  "accountId": "acct-123",
  "balance": "125.00",
  "currency": "USD"
}
```

---

## Test 6: Invalid Event Type

Payload:

```json
{
  "eventId": "evt-invalid",
  "accountId": "acct-123",
  "type": "TRANSFER",
  "amount": 100,
  "currency": "USD",
  "eventTimestamp": "2026-05-15T14:02:11Z"
}
```

Expected Result:

- HTTP `422 Unprocessable Entity`

---

## Test 7: Negative Amount

Payload:

```json
{
  "eventId": "evt-negative",
  "accountId": "acct-123",
  "type": "CREDIT",
  "amount": -10,
  "currency": "USD",
  "eventTimestamp": "2026-05-15T14:02:11Z"
}
```

Expected Result:

- HTTP `422 Unprocessable Entity`

---

# Design Decisions

## Idempotency

`eventId` is used as the unique identifier for events.

If the same `eventId` is submitted multiple times:

- The original event is returned
- No duplicate record is inserted
- Balance is not modified again

Duplicate requests return HTTP `200 OK`.

---

## Out-of-Order Event Handling

Events may arrive out of chronological order.

Events are always retrieved ordered by:

```text
eventTimestamp
```

This guarantees chronological ordering regardless of arrival sequence.

---

## Balance Computation

Balance is calculated using:

```text
sum(CREDIT amounts) - sum(DEBIT amounts)
```

This ensures balance correctness even when events arrive late.

---

# Validation Rules

The API rejects:

- Missing required fields
- Zero or negative amounts
- Invalid event types
- Malformed payloads

Validation errors return HTTP `422`.

---

# Database

SQLite is used as an embedded local database.

No external database setup is required.

Database file:

```text
event_ledger.db
```

---

# Automated Test Coverage

Tests include:

- Event creation
- Duplicate event handling
- Out-of-order event arrival
- Balance computation
- Invalid payload validation
- Missing field validation
- Event retrieval
- 404 handling

---

# Implemented Bonus Features

- Pagination support using limit and offset
- Swagger/OpenAPI documentation through FastAPI
- Concurrency handling note using eventId primary key constraint

# Future Improvements

- Docker containerization
- Authentication and authorization
- Multi-currency support
- Production database integration