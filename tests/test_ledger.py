import pytest
import uuid
from domain.value_objects import AccountId, IdempotencyKeyId, TransactionId
from domain.entities import EntryLine, EntryType, Transaction
from domain.errors import UnbalancedTransactionError, ZeroAmountError
from application.errors import DomainRuleViolationError
from application.use_cases import TransferUseCase, TransferRequest
from application.ports import LedgerRepository

def test_transaction_must_be_balanced_to_succeed():
    from_acc = AccountId(uuid.uuid4())
    to_acc = AccountId(uuid.uuid4())
    idem_key = IdempotencyKeyId(uuid.uuid4())

    debit = EntryLine(account_id=from_acc, amount=1000, operation=EntryType.DEBIT)
    credit = EntryLine(account_id=to_acc, amount=1000, operation=EntryType.CREDIT)

    tx = Transaction(idempotency_key=idem_key, lines=[debit, credit])
    assert tx.id is not None
    assert len(tx.lines) == 2

def test_transaction_fails_when_unbalanced():
    from_acc = AccountId(uuid.uuid4())
    to_acc = AccountId(uuid.uuid4())
    idem_key = IdempotencyKeyId(uuid.uuid4())

    debit = EntryLine(account_id=from_acc, amount=1000, operation=EntryType.DEBIT)
    credit = EntryLine(account_id=to_acc, amount=500, operation=EntryType.CREDIT)

    with pytest.raises(UnbalancedTransactionError):
        Transaction(idempotency_key=idem_key, lines=[debit, credit])

class MockLedgerRepo(LedgerRepository):
    def __init__(self):
        self.saved_transactions = []

    async def save_transaction(self, transaction: Transaction) -> TransactionId:
        self.saved_transactions.append(transaction)
        return transaction.id

@pytest.mark.asyncio
async def test_transfer_executes_and_calls_repository():
    repo = MockLedgerRepo()
    use_case = TransferUseCase(repo)

    req = TransferRequest(
        idempotency_key=IdempotencyKeyId(uuid.uuid4()),
        from_account=AccountId(uuid.uuid4()),
        to_account=AccountId(uuid.uuid4()),
        amount=5000,
    )

    result = await use_case.execute(req)
    assert isinstance(result, TransactionId)
    assert len(repo.saved_transactions) == 1

@pytest.mark.asyncio
async def test_transfer_fails_with_zero_amount():
    repo = MockLedgerRepo()
    use_case = TransferUseCase(repo)

    req = TransferRequest(
        idempotency_key=IdempotencyKeyId(uuid.uuid4()),
        from_account=AccountId(uuid.uuid4()),
        to_account=AccountId(uuid.uuid4()),
        amount=0,
    )

    with pytest.raises(DomainRuleViolationError) as exc_info:
        await use_case.execute(req)
    
    assert isinstance(exc_info.value.domain_error, ZeroAmountError)
    assert len(repo.saved_transactions) == 0
