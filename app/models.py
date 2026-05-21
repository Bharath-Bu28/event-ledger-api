from sqlalchemy import Column, DateTime, JSON, Numeric, String

from app.database import Base


class Event(Base):
    __tablename__ = "events"

    event_id = Column(String, primary_key=True, index=True)
    account_id = Column(String, nullable=False, index=True)
    type = Column(String, nullable=False)
    amount = Column(Numeric(12, 2), nullable=False)
    currency = Column(String, nullable=False)
    event_timestamp = Column(DateTime, nullable=False, index=True)
    metadata_json = Column(JSON, nullable=True)