from datetime import datetime
from decimal import Decimal
from typing import Any, Dict, Literal, Optional

from pydantic import BaseModel, Field


class EventCreate(BaseModel):
    eventId: str = Field(..., min_length=1)
    accountId: str = Field(..., min_length=1)
    type: Literal["CREDIT", "DEBIT"]
    amount: Decimal = Field(..., gt=0)
    currency: str = Field(..., min_length=1)
    eventTimestamp: datetime
    metadata: Optional[Dict[str, Any]] = None


class EventResponse(EventCreate):
    pass


class BalanceResponse(BaseModel):
    accountId: str
    balance: Decimal
    currency: str = "USD"