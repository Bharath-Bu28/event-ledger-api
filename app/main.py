from decimal import Decimal

from fastapi import Depends, FastAPI, HTTPException, Query, status
from fastapi.encoders import jsonable_encoder
from fastapi.responses import JSONResponse
from sqlalchemy.orm import Session

from app.database import Base, engine, get_db
from app.models import Event
from app.schemas import BalanceResponse, EventCreate, EventResponse

Base.metadata.create_all(bind=engine)

app = FastAPI(title="Event Ledger API")


def to_response(event: Event) -> EventResponse:
    return EventResponse(
        eventId=event.event_id,
        accountId=event.account_id,
        type=event.type,
        amount=event.amount,
        currency=event.currency,
        eventTimestamp=event.event_timestamp,
        metadata=event.metadata_json,
    )


@app.post("/events", response_model=EventResponse, status_code=status.HTTP_201_CREATED)
def create_event(payload: EventCreate, db: Session = Depends(get_db)):
    existing_event = db.query(Event).filter(Event.event_id == payload.eventId).first()

    if existing_event:
        return JSONResponse(
            status_code=status.HTTP_200_OK,
            content=jsonable_encoder(to_response(existing_event)),
        )

    event = Event(
        event_id=payload.eventId,
        account_id=payload.accountId,
        type=payload.type,
        amount=payload.amount,
        currency=payload.currency,
        event_timestamp=payload.eventTimestamp,
        metadata_json=payload.metadata,
    )

    db.add(event)
    db.commit()
    db.refresh(event)

    return to_response(event)


@app.get("/events/{event_id}", response_model=EventResponse)
def get_event(event_id: str, db: Session = Depends(get_db)):
    event = db.query(Event).filter(Event.event_id == event_id).first()

    if not event:
        raise HTTPException(status_code=404, detail="Event not found")

    return to_response(event)


@app.get("/events", response_model=list[EventResponse])
def list_events(
    account: str = Query(...),
    limit: int = Query(100, ge=1, le=500),
    offset: int = Query(0, ge=0),
    db: Session = Depends(get_db),
):
    events = (
        db.query(Event)
        .filter(Event.account_id == account)
        .order_by(Event.event_timestamp.asc())
        .offset(offset)
        .limit(limit)
        .all()
    )

    return [to_response(event) for event in events]


@app.get("/accounts/{account_id}/balance", response_model=BalanceResponse)
def get_balance(account_id: str, db: Session = Depends(get_db)):
    events = db.query(Event).filter(Event.account_id == account_id).all()

    balance = Decimal("0.00")
    currency = "USD"

    for event in events:
        currency = event.currency

        if event.type == "CREDIT":
            balance += event.amount
        elif event.type == "DEBIT":
            balance -= event.amount

    return BalanceResponse(
        accountId=account_id,
        balance=balance,
        currency=currency,
    )