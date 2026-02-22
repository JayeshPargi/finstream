from pydantic import BaseModel
from datetime import datetime

class TransactionCreate(BaseModel):
    transaction_id: str
    user_id: int
    amount: float
    merchant: str
    location: str
    payment_method: str

class TransactionResponse(BaseModel):
    transaction_id: str
    user_id: int
    amount: float
    merchant: str
    location: str
    payment_method: str
    is_fraud: bool
    created_at: datetime

    class Config:
        from_attributes = True