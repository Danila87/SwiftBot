from sqlalchemy.ext.asyncio import (
    create_async_engine,
    AsyncEngine,
)
from abc import ABC, abstractmethod

from config import environment_configuration


class SQLEngine(ABC):
    @abstractmethod
    async def get_engine(self) -> AsyncEngine:
        ...


class SQLLiteEngine(SQLEngine):
    def __init__(self, url: str):
        self.engine: AsyncEngine = create_async_engine(
            f"sqlite+aiosqlite:///{url}.db"
        )

    def get_engine(self) -> AsyncEngine:
        return self.engine


sqlite_engine = SQLLiteEngine(url=environment_configuration.db_url)
