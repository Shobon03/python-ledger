from domain.value_objects.account import AccountId

class DomainError(Exception):
    """Base domain exception"""
    pass

class UnbalancedTransactionError(DomainError):
    def __init__(self):
        super().__init__("Transaction is unbalanced: debits and credits do not match")

class ZeroAmountError(DomainError):
    def __init__(self):
        super().__init__("Amount must be greater than zero")

class InsufficientFundsError(DomainError):
    def __init__(self, account_id: AccountId):
        self.account_id = account_id
        super().__init__(f"Insufficient funds for account: {account_id}")
