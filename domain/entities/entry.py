from enum import Enum
from dataclasses import dataclass
from domain.value_objects.account import AccountId

class EntryType(str, Enum):
    DEBIT = "DEBIT"
    CREDIT = "CREDIT"

@dataclass
class EntryLine:
    account_id: AccountId
    amount: int  # stored in cents/unsigned equivalent to u64
    operation: EntryType
