import logging
from domain.value_objects import AccountId
from application.ports.repository import BalanceQueryRepository, AccountBalance

logger = logging.getLogger(__name__)

class GetBalanceQuery:
    def __init__(self, repository: BalanceQueryRepository):
        self.repository = repository

    async def execute(self, account_id: AccountId) -> AccountBalance:
        logger.info(f"Querying account balance for: {account_id}")
        try:
            balance = await self.repository.get_balance(account_id)
            logger.info(f"Balance query succeeded: {balance.balance}")
            return balance
        except Exception as e:
            logger.error(f"Balance query failed: {e}")
            raise e
