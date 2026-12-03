from sqlalchemy.ext.asyncio import (
    create_async_engine,
    AsyncEngine,
)
from abc import ABC, abstractmethod
from dataclasses import dataclass
from config import environment_configuration


@dataclass(frozen=True)
class Credentials:
    DB_USER: str
    DB_PASS: str
    DB_HOST: str
    DB_PORT: int
    DB_NAME: str


class SQLEngine(ABC):
    @abstractmethod
    async def get_engine(self) -> AsyncEngine:
        ...


class PostgresEngine(SQLEngine):
    def __init__(self, credentials: Credentials):
        self._engine = create_async_engine(
            'postgresql+asyncpg://{}:{}@{}:{}/{}'.format(
                credentials.DB_USER,
                credentials.DB_PASS,
                credentials.DB_HOST,
                credentials.DB_PORT,
                credentials.DB_NAME,
            ),
            # echo=True,
            # echo_pool="debug"
        )


    def get_engine(self) -> AsyncEngine:
        return self._engine


pg_engine = PostgresEngine(
        credentials=Credentials(
            DB_USER=environment_configuration.db_user,
            DB_PASS=environment_configuration.db_pass,
            DB_HOST=environment_configuration.db_host,
            DB_PORT=environment_configuration.db_port,
            DB_NAME=environment_configuration.db_name,
        )
)
