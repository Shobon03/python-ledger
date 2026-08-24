import time
import uuid
from typing import List, Optional
from domain.value_objects.transaction import TransactionId
from domain.value_objects.idempotency import IdempotencyKeyId
from domain.entities.entry import EntryLine, EntryType
from domain.errors import UnbalancedTransactionError

class Transaction:
    def __init__(
        self,
        idempotency_key: IdempotencyKeyId,
        lines: List[EntryLine],
        id: Optional[TransactionId] = None,
        timestamp: Optional[int] = None
    ):
        debits = sum(line.amount for line in lines if line.operation == EntryType.DEBIT)
        credits = sum(line.amount for line in lines if line.operation == EntryType.CREDIT)

        if debits != credits:
            raise UnbalancedTransactionError()

        self.id = id or TransactionId(uuid.uuid7())
        self.idempotency_key = idempotency_key
        self.timestamp = timestamp or int(time.time())
        self.lines = lines

    def __repr__(self):
        return f"Transaction(id={self.id}, idempotency_key={self.idempotency_key}, timestamp={self.timestamp}, lines={self.lines})"
