from sqlalchemy.ext.asyncio import AsyncSession, async_sessionmaker

from database.engine import SQLEngine, pg_engine


async def get_session(engine: SQLEngine) -> AsyncSession:
    return AsyncSession(await engine.get_engine())


sqlite_session_maker = async_sessionmaker(pg_engine.get_engine())
