"""Модели в таблице"""

import uuid
from datetime import datetime, timezone

from sqlalchemy import Column, DateTime, Numeric
from sqlalchemy.dialects.postgresql import UUID

from .database import Base


class Wallet(Base):
    """Модель кошелька пользователя"""

    __tablename__ = "wallets"

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4, index=True)
    balance = Column(Numeric(10, 2), default=0.00, nullable=False)
    created_at = Column(
        DateTime,
        default=lambda: datetime.now(timezone.utc).replace(microsecond=0, tzinfo=None),
        nullable=False,
    )

    def __repr__(self) -> str:
        return f"Wallet(id={self.id}, balance={self.balance})"
