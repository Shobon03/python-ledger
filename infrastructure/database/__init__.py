from sqlalchemy.ext.asyncio import create_async_engine, AsyncSession, async_sessionmaker
from infrastructure.database.models import Base
from infrastructure.database.postgres_repo import PostgresLedgerRepo

async def init_db(database_url: str):
    """Initializes the database engine and creates tables if they don't exist."""
    engine = create_async_engine(database_url, echo=False)
    session_factory = async_sessionmaker(engine, expire_on_commit=False, class_=AsyncSession)
    
    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)
        
    return engine, session_factory

__all__ = ["PostgresLedgerRepo", "init_db"]
