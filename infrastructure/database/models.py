from sqlalchemy import Column, String, BigInteger, ForeignKey
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.orm import declarative_base, relationship

Base = declarative_base()

class DBTransaction(Base):
    __tablename__ = "transactions"

    id = Column(UUID(as_uuid=True), primary_key=True)
    idempotency_key = Column(UUID(as_uuid=True), unique=True, nullable=False, index=True)
    timestamp = Column(BigInteger, nullable=False)

    lines = relationship("DBEntryLine", back_populates="transaction", cascade="all, delete-orphan", lazy="joined")

class DBEntryLine(Base):
    __tablename__ = "entry_lines"

    id = Column(BigInteger, primary_key=True, autoincrement=True)
    transaction_id = Column(UUID(as_uuid=True), ForeignKey("transactions.id", ondelete="CASCADE"), nullable=False, index=True)
    account_id = Column(UUID(as_uuid=True), nullable=False, index=True)
    amount = Column(BigInteger, nullable=False)
    operation = Column(String(10), nullable=False)  # DEBIT or CREDIT

    transaction = relationship("DBTransaction", back_populates="lines")
