from fastapi import FastAPI, Query, Path
from fastapi.responses import JSONResponse, PlainTextResponse
from uuid import UUID
import logging

from domain.value_objects import AccountId, IdempotencyKeyId
from application import (
    TransferUseCase,
    TransferRequest,
    GetBalanceQuery,
    GetStatementQuery,
    AppError,
    DomainRuleViolationError,
    IdempotencyConflictError,
    InfrastructureError,
)
from presentation.dtos import (
    TransferRequestDTO,
    BalanceResponseDTO,
    StatementResponseDTO,
    TransactionDTO,
    EntryLineDTO,
)

logger = logging.getLogger(__name__)

def create_app(
    transfer_use_case: TransferUseCase,
    get_balance_query: GetBalanceQuery,
    get_statement_query: GetStatementQuery,
) -> FastAPI:
    app = FastAPI(title="Python Ledger", version="1.0.0")

    @app.exception_handler(AppError)
    async def app_error_handler(request, exc: AppError):
        if isinstance(exc, DomainRuleViolationError):
            logger.warning(f"Business validation error: {exc}")
            return JSONResponse(
                status_code=422,
                content={"detail": str(exc)},
            )
        elif isinstance(exc, IdempotencyConflictError):
            logger.warning(f"Idempotency conflict: {exc.existing_transaction_id}")
            return JSONResponse(
                status_code=409,
                content={"detail": f"Idempotency conflict: {exc.existing_transaction_id}"},
            )
        elif isinstance(exc, InfrastructureError):
            logger.error(f"Internal server error: {exc}")
            return JSONResponse(
                status_code=500,
                content={"detail": "Internal server error"},
            )
        logger.error(f"Unhandled AppError: {exc}")
        return JSONResponse(
            status_code=500,
            content={"detail": "Internal server error"},
        )

    @app.post("/transfers")
    async def handle_transfer(payload: TransferRequestDTO):
        req = TransferRequest(
            idempotency_key=IdempotencyKeyId(payload.idempotency_key),
            from_account=AccountId(payload.from_account),
            to_account=AccountId(payload.to_account),
            amount=payload.amount,
        )
        transaction_id = await transfer_use_case.execute(req)
        return PlainTextResponse(str(transaction_id.value), status_code=201)

    @app.get("/accounts/{account_id}/balance", response_model=BalanceResponseDTO)
    async def get_balance(account_id: UUID = Path(...)):
        balance = await get_balance_query.execute(AccountId(account_id))
        return BalanceResponseDTO(
            account_id=balance.account_id.value,
            balance=balance.balance,
        )

    @app.get("/accounts/{account_id}/transactions", response_model=StatementResponseDTO)
    async def get_statement(
        account_id: UUID = Path(...),
        limit: int = Query(20, ge=1),
        offset: int = Query(0, ge=0),
    ):
        statement = await get_statement_query.execute(
            AccountId(account_id), limit=limit, offset=offset
        )
        transactions_dto = [
            TransactionDTO(
                id=tx.id.value,
                idempotency_key=tx.idempotency_key.value,
                timestamp=tx.timestamp,
                lines=[
                    EntryLineDTO(
                        account_id=line.account_id.value,
                        amount=line.amount,
                        operation=line.operation.value,
                    )
                    for line in tx.lines
                ],
            )
            for tx in statement.transactions
        ]
        return StatementResponseDTO(
            account_id=statement.account_id.value,
            transactions=transactions_dto,
        )

    return app
