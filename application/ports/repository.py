from abc import ABC, abstractmethod
from dataclasses import dataclass
from typing import List
from domain.entities.transaction import Transaction
from domain.value_objects.transaction import TransactionId
from domain.value_objects.account import AccountId

@dataclass
class AccountBalance:
    account_id: AccountId
    balance: int  # in cents / negative for debit balance if appropriate, positive for credit

@dataclass
class AccountStatement:
    account_id: AccountId
    transactions: List[Transaction]

class LedgerRepository(ABC):
    @abstractmethod
    async def save_transaction(self, transaction: Transaction) -> TransactionId:
        """Saves a transaction to the storage. Raises IdempotencyConflictError if already exists."""
        pass

class BalanceQueryRepository(ABC):
    @abstractmethod
    async def get_balance(self, account_id: AccountId) -> AccountBalance:
        """Retrieves the balance for a given account."""
        pass

class StatementQueryRepository(ABC):
    @abstractmethod
    async def get_statement(self, account_id: AccountId, limit: int, offset: int) -> AccountStatement:
        """Retrieves a page of transactions for a given account."""
        pass
