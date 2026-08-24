import logging
from dataclasses import dataclass
from domain.value_objects import AccountId, IdempotencyKeyId, TransactionId
from domain.entities import EntryLine, EntryType, Transaction
from domain.errors import ZeroAmountError, DomainError
from application.errors import DomainRuleViolationError, IdempotencyConflictError
from application.ports.repository import LedgerRepository

logger = logging.getLogger(__name__)

@dataclass
class TransferRequest:
    idempotency_key: IdempotencyKeyId
    from_account: AccountId
    to_account: AccountId
    amount: int

class TransferUseCase:
    def __init__(self, repository: LedgerRepository):
        self.repository = repository

    async def execute(self, req: TransferRequest) -> TransactionId:
        logger.info(f"Processing transfer request: from={req.from_account}, to={req.to_account}, amount={req.amount}")

        if req.amount == 0:
            logger.warning("Transfer rejected: amount must be greater than zero")
            raise DomainRuleViolationError(ZeroAmountError())

        debit = EntryLine(
            account_id=req.from_account,
            amount=req.amount,
            operation=EntryType.DEBIT,
        )

        credit = EntryLine(
            account_id=req.to_account,
            amount=req.amount,
            operation=EntryType.CREDIT,
        )

        try:
            transaction = Transaction(
                idempotency_key=req.idempotency_key,
                lines=[debit, credit]
            )
        except DomainError as e:
            raise DomainRuleViolationError(e)

        try:
            transaction_id = await self.repository.save_transaction(transaction)
            logger.info("Transfer completed successfully")
            return transaction_id
        except IdempotencyConflictError as e:
            logger.info(f"Transaction already processed, returning cached transaction ID: {e.existing_transaction_id}")
            return e.existing_transaction_id
        except Exception as e:
            logger.error(f"Failed to persist transfer transaction: {e}")
            raise e
