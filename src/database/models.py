import datetime
from typing import Optional

from sqlalchemy import ForeignKey, func, DateTime, BigInteger
from sqlalchemy.orm import (
    DeclarativeBase,
    mapped_column,
    Mapped,
    relationship,
)


class BaseModel(DeclarativeBase):
    id: Mapped[int] = mapped_column(primary_key=True, autoincrement=True)
    dt_create: Mapped[datetime.datetime] = mapped_column(server_default=func.now())
    dt_update: Mapped[datetime.datetime] = mapped_column(server_default=func.now())


class User(BaseModel):
    __tablename__ = "tg_users"

    username: Mapped[str] = mapped_column()
    first_name: Mapped[Optional[str]] = mapped_column()
    last_name: Mapped[Optional[str]] = mapped_column()
    telegram_id: Mapped[int] = mapped_column(BigInteger, unique=True, nullable=False)

    rel_last_message = relationship("LastMessageHistory", back_populates="rel_users")


class LastMessageHistory(BaseModel):
    __tablename__ = "last_message_history"

    user_id: Mapped[int] = mapped_column(ForeignKey("tg_users.id"))
    last_message_date: Mapped[datetime.datetime] = mapped_column(DateTime(timezone=True))

    rel_users = relationship("User", back_populates="rel_last_message")
