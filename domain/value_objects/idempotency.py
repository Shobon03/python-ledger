from uuid import UUID

class IdempotencyKeyId:
    def __init__(self, value: UUID):
        if not isinstance(value, UUID):
            if isinstance(value, str):
                value = UUID(value)
            else:
                raise TypeError("IdempotencyKeyId must be a UUID or a UUID string")
        self.value = value

    def __eq__(self, other):
        if isinstance(other, IdempotencyKeyId):
            return self.value == other.value
        if isinstance(other, UUID):
            return self.value == other
        return False

    def __hash__(self):
        return hash(self.value)

    def __str__(self):
        return str(self.value)

    def __repr__(self):
        return f"IdempotencyKeyId({self.value})"
