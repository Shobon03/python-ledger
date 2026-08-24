from uuid import UUID

TREASURY_ACCOUNT_ID = UUID('00000000-0000-0000-0000-000000000000')

class AccountId:
    def __init__(self, value: UUID):
        if not isinstance(value, UUID):
            if isinstance(value, str):
                value = UUID(value)
            else:
                raise TypeError("AccountId must be a UUID or a UUID string")
        self.value = value

    def __eq__(self, other):
        if isinstance(other, AccountId):
            return self.value == other.value
        if isinstance(other, UUID):
            return self.value == other
        return False

    def __hash__(self):
        return hash(self.value)

    def __str__(self):
        return str(self.value)

    def __repr__(self):
        return f"AccountId({self.value})"
