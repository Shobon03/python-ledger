from domain.errors import DomainError
from domain.value_objects.transaction import TransactionId

class AppError(Exception):
    """Base application exception"""
    pass

class DomainRuleViolationError(AppError):
    def __init__(self, domain_error: DomainError):
        self.domain_error = domain_error
        super().__init__(str(domain_error))

class InfrastructureError(AppError):
    def __init__(self, message: str):
        self.message = message
        super().__init__(message)

class IdempotencyConflictError(AppError):
    def __init__(self, existing_transaction_id: TransactionId):
        self.existing_transaction_id = existing_transaction_id
        super().__init__(f"Idempotency key was already processed. Returning original transaction: {existing_transaction_id}")
