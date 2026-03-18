"""Схемы валидации данных для операций с кошельком"""

from datetime import datetime
from decimal import Decimal
from enum import Enum
from uuid import UUID

from pydantic import BaseModel, Field


class OperationType(str, Enum):
    """Типы операций над кошельком"""

    DEPOSIT = "DEPOSIT"
    WITHDRAW = "WITHDRAW"


class WalletOperationRequest(BaseModel):
    """Схема запроса для операции над кошельком"""

    operation_type: OperationType
    amount: Decimal = Field(
        ..., gt=0, decimal_places=2, description="Сумма операции (должна быть > 0)"
    )

    class Config:
        json_schema_extra = {
            "example": {
                "operation_type": "DEPOSIT",
                "amount": 1000.00,
            }
        }


class WalletResponse(BaseModel):
    """Схема ответа с информацией о кошельке"""

    wallet_id: UUID = Field(validation_alias="id")
    balance: Decimal = Field(..., decimal_places=2)
    created_at: datetime

    class Config:
        from_attributes = True
        json_schema_extra = {
            "example": {
                "wallet_id": "550e8400-e29b-41d4-a716-446655440000",
                "balance": 1000.00,
                "created_at": "2026-03-17T10:00:00",
            }
        }


class WalletOperationResponse(BaseModel):
    """Схема ответа после операции над кошельком"""

    wallet_id: UUID
    operation_type: OperationType
    amount: Decimal
    balance: Decimal

    class Config:
        from_attributes = True
        json_schema_extra = {
            "example": {
                "wallet_id": "550e8400-e29b-41d4-a716-446655440000",
                "operation_type": "DEPOSIT",
                "amount": 1000.00,
                "balance": 1500.00,
            }
        }


class WalletCreateRequest(BaseModel):
    """Схема запроса для создания кошелька"""

    balance: Decimal = Field(
        ..., ge=0, decimal_places=2, description="Начальный баланс (должен быть >= 0)"
    )

    class Config:
        json_schema_extra = {
            "example": {
                "balance": 1000.00,
            }
        }
