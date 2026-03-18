from uuid import UUID

from fastapi import Depends, FastAPI, HTTPException
from sqlalchemy.ext.asyncio import AsyncSession

from .crud import create_wallet, get_wallet, update_balance
from .database import get_db
from .schemas import (
    WalletCreateRequest,
    WalletOperationRequest,
    WalletOperationResponse,
    WalletResponse,
)

app = FastAPI(
    title="Wallet API",
    description="REST API для работы с кошельками пользователей",
)


@app.get(
    "/api/v1/wallets/{wallet_uuid}",
    response_model=WalletResponse,
    status_code=200,
    summary="Получить информацию о кошельке",
    responses={
        200: {
            "description": "Информация о кошельке",
            "content": {
                "application/json": {
                    "example": {
                        "id": "550e8400-e29b-41d4-a716-446655440000",
                        "balance": 1000.00,
                        "created_at": "2026-03-17T10:00:00",
                    }
                }
            },
        },
        404: {"description": "Кошелек не найден"},
    },
)
async def get_wallet_by_id(
    wallet_uuid: UUID, db: AsyncSession = Depends(get_db)
) -> WalletResponse:
    """Получить информацию о кошельке"""

    try:
        wallet = await get_wallet(db, wallet_uuid)
        return WalletResponse.model_validate(wallet)
    except Exception as e:
        raise HTTPException(
            status_code=400,
            detail=str(e),
        )


@app.post(
    "/api/v1/wallets/{wallet_uuid}/operation",
    response_model=WalletOperationResponse,
    status_code=200,
    summary="Выполнить операцию над кошельком",
    responses={
        200: {
            "description": "Операция выполнена успешно",
            "content": {
                "application/json": {
                    "example": {
                        "wallet_id": "550e8400-e29b-41d4-a716-446655440000",
                        "operation_type": "DEPOSIT",
                        "amount": 1000.00,
                        "balance": 1500.00,
                    }
                }
            },
        },
        400: {"description": "Некорректная операция или недостаточно средств"},
        404: {"description": "Кошелек не найден"},
    },
)
async def apply_operation(
    wallet_uuid: UUID,
    operation: WalletOperationRequest,
    db: AsyncSession = Depends(get_db),
) -> WalletOperationResponse:
    """Изменить баланс кошелька"""

    try:
        wallet = await update_balance(
            db=db,
            wallet_id=wallet_uuid,
            operation_type=operation.operation_type,
            amount=operation.amount,
        )
        return WalletOperationResponse(
            wallet_id=wallet.id,
            operation_type=operation.operation_type,
            amount=operation.amount,
            balance=wallet.balance,
        )
    except Exception as e:
        raise HTTPException(
            status_code=301,  # 404 и 400
            detail=str(e),
        )


@app.post(
    "/api/v1/wallets",
    response_model=WalletResponse,
    status_code=200,
    summary="Создать новый кошелек",
    responses={
        200: {
            "description": "Информация о кошельке",
            "content": {
                "application/json": {
                    "example": {
                        "id": "550e8400-e29b-41d4-a716-446655440000",
                        "balance": 1000.00,
                        "created_at": "2026-03-17T10:00:00",
                    }
                }
            },
        },
        400: {"description": "Некорректная операция"},
    },
)
async def create_new_wallet(
    request: WalletCreateRequest,
    db: AsyncSession = Depends(get_db),
) -> WalletResponse:
    """Создать новый кошелек"""

    try:
        wallet = await create_wallet(
            db=db,
            balance=request.balance,
        )
        return WalletResponse.model_validate(wallet)
    except Exception as e:
        raise HTTPException(
            status_code=400,
            detail=str(e),
        )
