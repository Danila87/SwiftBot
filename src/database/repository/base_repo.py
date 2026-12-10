from typing import (  # noqa: UP035
    Generic,
    Sequence,
    TypeVar,
)

from sqlalchemy import delete, inspect, select, update
from sqlalchemy.ext.asyncio import AsyncSession

from database.models import BaseModel

ModelT = TypeVar("ModelT", bound=BaseModel)


class BaseRepo(Generic[ModelT]):
    model: type[ModelT]

    def __init__(self, session: AsyncSession):
        self._session: AsyncSession = session

    def get_primary_key(self):
        name_primary_key = inspect(self.model).primary_key[0].key
        return getattr(self.model, name_primary_key)  # type: ignore

    def get_model_columns(self):
        inspector = inspect(self.model)
        return inspector.columns.keys()

    def check_body(self, body: list[dict] | dict) -> list[str]:
        """Проверяет наличие переданных ключей в модели."""
        model_keys = self.get_model_columns()
        error_keys = []

        if isinstance(body, list):
            for row in body:
                error_keys.extend(
                    [key for key, value in row.items() if key not in model_keys]
                )
        else:
            error_keys.extend(
                [key for key, value in body.items() if key not in model_keys]
            )

        return error_keys

    async def get_data_by_ids(self, row_ids: list[int]) -> Sequence[ModelT]:
        primary_key = self.get_primary_key()
        query = select(self.model).filter(primary_key.in_(row_ids))
        result = await self._session.scalars(query)
        return result.all()

    async def get_data(
        self,
        row_ids: list[int] | None = None,
        row_filter: dict | None = None,
        limit: int | None = None,
        offset: int | None = None,
    ):
        primary_key = self.get_primary_key()
        query = select(self.model)

        if row_ids:
            query = query.filter(primary_key.in_(row_ids))
        if row_filter:
            query = query.filter_by(**row_filter)
        if limit and offset:
            query = query.limit(limit).offset(offset)

        query = query.order_by(primary_key)
        data = await self._session.scalars(query)
        return data.all()

    async def delete_data(self, row_ids: list[int]) -> Sequence[ModelT]:
        primary_key = self.get_primary_key()
        query = delete(self.model).where(primary_key.in_(row_ids)).returning(self.model)
        deleted = await self._session.scalars(query)
        await self._session.flush()
        return deleted.all()

    async def insert_data(self, body: list[dict] | dict) -> list[ModelT]:
        data = [
            self.model(**item) for item in (body if isinstance(body, list) else [body])
        ]
        self._session.add_all(data)
        await self._session.flush()
        return data

    async def update_data(self, body: dict) -> ModelT | None:
        primary_key = self.get_primary_key()
        if primary_key.name not in body.keys():  # noqa: SIM118
            raise KeyError("Не найден первичный ключ в данных")

        query = (
            update(self.model)
            .where(primary_key == body["id"])
            .values(**body)
            .returning(self.model)
        )
        result = await self._session.scalars(query)
        return result.first()
