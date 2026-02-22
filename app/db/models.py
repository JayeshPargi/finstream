from sqlalchemy import Column, Integer, Float, String, DateTime, UniqueConstraint
from app.db.database import Base

class TransactionRecord(Base):
    __tablename__ = "transactions"

    id = Column(Integer, primary_key=True, index=True)
    transaction_id = Column(String, nullable=False, unique=True, index=True)

    symbol = Column(String, nullable=False, index=True)
    price = Column(Float, nullable=False)
    quantity = Column(Integer, nullable=False)

    # store ISO string as text OR switch to DateTime parsing later
    timestamp = Column(String, nullable=False)

    __table_args__ = (
        UniqueConstraint("transaction_id", name="uq_transaction_id"),
    )