import logging
from domain.value_objects import AccountId
from application.ports.repository import StatementQueryRepository, AccountStatement

logger = logging.getLogger(__name__)

class GetStatementQuery:
    def __init__(self, repository: StatementQueryRepository):
        self.repository = repository

    async def execute(self, account_id: AccountId, limit: int = 20, offset: int = 0) -> AccountStatement:
        logger.info(f"Querying account statement for: {account_id}, limit={limit}, offset={offset}")
        try:
            statement = await self.repository.get_statement(account_id, limit, offset)
            logger.info(f"Statement query succeeded: transactions_count={len(statement.transactions)}")
            return statement
        except Exception as e:
            logger.error(f"Statement query failed: {e}")
            raise e
