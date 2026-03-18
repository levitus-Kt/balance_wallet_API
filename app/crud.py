"""Логика изменения баланса"""

from decimal import Decimal
from uuid import UUID

from fastapi import HTTPException
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from .models import Wallet
from .schemas import OperationType


async def get_wallet(db: AsyncSession, wallet_id: UUID) -> Wallet:
    """Получить информацию о кошельке"""

    result = await db.execute(select(Wallet).where(Wallet.id == wallet_id))
    wallet = result.scalar_one_or_none()
    if not wallet:
        raise HTTPException(status_code=404, detail="Кошелек не найден")
    return wallet


async def update_balance(
    db: AsyncSession, wallet_id: UUID, operation_type: OperationType, amount: Decimal
) -> Wallet:
    """Выполнить операцию над кошельком"""

    # Проверка на отрицательную сумму
    if amount <= 0:
        raise HTTPException(status_code=400, detail="Сумма должна быть положительной")

    # Проверка на корректный тип операции
    if operation_type not in [OperationType.WITHDRAW, OperationType.DEPOSIT]:
        raise HTTPException(status_code=400, detail="Неверный тип операции")

    # Получить кошелек с блокировкой для предотвращения race condition
    result = await db.execute(
        select(Wallet).where(Wallet.id == wallet_id).with_for_update()
    )
    wallet = result.scalar_one_or_none()

    if not wallet:
        raise HTTPException(status_code=404, detail="Кошелек не найден")

    # Выполнение операции
    if operation_type == OperationType.DEPOSIT:
        wallet.balance += amount
    elif operation_type == OperationType.WITHDRAW:
        if wallet.balance < amount:
            raise HTTPException(
                status_code=400,
                detail=f"Недостаточно средств. Доступно: {wallet.balance}",
            )
        wallet.balance -= amount

    await db.commit()
    await db.refresh(wallet)
    return wallet


async def create_wallet(db: AsyncSession, balance: Decimal = 0.00) -> Wallet:
    """Создать новый кошелек"""
    try:
        wallet = Wallet(balance=balance)
        db.add(wallet)
        await db.commit()
        await db.refresh(wallet)
        return wallet
    except Exception as e:
        await db.rollback()
        raise HTTPException(status_code=500, detail=str(e))
