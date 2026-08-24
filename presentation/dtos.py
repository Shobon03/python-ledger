from pydantic import BaseModel, Field
from uuid import UUID
from typing import List

class TransferRequestDTO(BaseModel):
    from_account: UUID
    to_account: UUID
    amount: int = Field(..., gt=0, description="Amount must be greater than zero")
    idempotency_key: UUID

class BalanceResponseDTO(BaseModel):
    account_id: UUID
    balance: int

class EntryLineDTO(BaseModel):
    account_id: UUID
    amount: int
    operation: str

class TransactionDTO(BaseModel):
    id: UUID
    idempotency_key: UUID
    timestamp: int
    lines: List[EntryLineDTO]

class StatementResponseDTO(BaseModel):
    account_id: UUID
    transactions: List[TransactionDTO]
