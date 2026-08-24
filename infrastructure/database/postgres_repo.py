import logging
from sqlalchemy.future import select
from sqlalchemy.exc import IntegrityError
from sqlalchemy import func, case

from domain.entities.transaction import Transaction
from domain.entities.entry import EntryLine, EntryType
from domain.value_objects.transaction import TransactionId
from domain.value_objects.account import AccountId
from domain.value_objects.idempotency import IdempotencyKeyId

from application.ports.repository import (
    LedgerRepository,
    BalanceQueryRepository,
    StatementQueryRepository,
    AccountBalance,
    AccountStatement,
)
from application.errors import IdempotencyConflictError
from infrastructure.database.models import DBTransaction, DBEntryLine

logger = logging.getLogger(__name__)

class PostgresLedgerRepo(LedgerRepository, BalanceQueryRepository, StatementQueryRepository):
    def __init__(self, session_factory):
        self.session_factory = session_factory

    async def save_transaction(self, transaction: Transaction) -> TransactionId:
        async with self.session_factory() as session:
            # Check idempotency first
            stmt = select(DBTransaction).where(DBTransaction.idempotency_key == transaction.idempotency_key.value)
            res = await session.execute(stmt)
            existing = res.scalars().first()
            if existing:
                raise IdempotencyConflictError(TransactionId(existing.id))

            db_tx = DBTransaction(
                id=transaction.id.value,
                idempotency_key=transaction.idempotency_key.value,
                timestamp=transaction.timestamp,
            )
            db_tx.lines = [
                DBEntryLine(
                    account_id=line.account_id.value,
                    amount=line.amount,
                    operation=line.operation.value,
                )
                for line in transaction.lines
            ]

            session.add(db_tx)
            try:
                await session.commit()
                return transaction.id
            except IntegrityError as e:
                await session.rollback()
                # Check again if unique key violation occurred
                stmt = select(DBTransaction).where(DBTransaction.idempotency_key == transaction.idempotency_key.value)
                res = await session.execute(stmt)
                existing = res.scalars().first()
                if existing:
                    raise IdempotencyConflictError(TransactionId(existing.id))
                raise e

    async def get_balance(self, account_id: AccountId) -> AccountBalance:
        async with self.session_factory() as session:
            # Sum CREDITS as positive, DEBITS as negative to match Ledger behavior
            stmt = select(
                func.coalesce(
                    func.sum(
                        case(
                            (DBEntryLine.operation == "CREDIT", DBEntryLine.amount),
                            else_=-DBEntryLine.amount
                        )
                    ),
                    0
                )
            ).where(DBEntryLine.account_id == account_id.value)
            
            res = await session.execute(stmt)
            balance_val = res.scalar() or 0
            return AccountBalance(account_id=account_id, balance=int(balance_val))

    async def get_statement(self, account_id: AccountId, limit: int, offset: int) -> AccountStatement:
        async with self.session_factory() as session:
            # Get transactions that contain entries for this account
            stmt = (
                select(DBTransaction)
                .join(DBEntryLine)
                .where(DBEntryLine.account_id == account_id.value)
                .order_by(DBTransaction.timestamp.desc(), DBTransaction.id.desc())
                .limit(limit)
                .offset(offset)
            )
            res = await session.execute(stmt)
            db_transactions = res.unique().scalars().all()

            transactions = []
            for db_tx in db_transactions:
                lines = [
                    EntryLine(
                        account_id=AccountId(line.account_id),
                        amount=line.amount,
                        operation=EntryType(line.operation),
                    )
                    for line in db_tx.lines
                ]
                transactions.append(
                    Transaction(
                        idempotency_key=IdempotencyKeyId(db_tx.idempotency_key),
                        lines=lines,
                        id=TransactionId(db_tx.id),
                        timestamp=db_tx.timestamp,
                    )
                )

            return AccountStatement(account_id=account_id, transactions=transactions)
