# Event Ledger API

A FastAPI-based Event Ledger API for financial transaction events.

The API handles duplicate event submissions, out-of-order event arrival, event listing, pagination, and account balance calculation.

## Tech Stack

- Python
- FastAPI
- SQLite
- SQLAlchemy
- Pytest

## Setup

Create and activate a virtual environment:

```bash
python3 -m venv .venv
source .venv/bin/activate