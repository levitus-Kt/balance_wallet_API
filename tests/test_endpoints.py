"""Тесты API endpoints"""

from uuid import UUID, uuid4

import pytest
from httpx import AsyncClient

from app.models import Wallet

from .conftest import async_session_maker


@pytest.mark.asyncio
async def test_get_wallet(client: AsyncClient, wallet_uuid: UUID):
    """Получение существующего кошелька"""

    # Создаем кошелек
    async with async_session_maker() as session:
        wallet = Wallet(id=wallet_uuid, balance=2500.00)
        session.add(wallet)
        await session.commit()

    response = await client.get(f"/api/v1/wallets/{wallet_uuid}")

    assert response.status_code == 200
    data = response.json()
    assert data["wallet_id"] == wallet_uuid
    assert data["balance"] == "2500.00"


@pytest.mark.asyncio
async def test_get_wallet_not_found(client: AsyncClient):
    """Получение несуществующего кошелька"""

    response = await client.get(f"/api/v1/wallets/{uuid4()}")
    assert response.status_code == 404
    assert "кошелек не найден" in response.json()["detail"].lower()


@pytest.mark.asyncio
async def test_deposit_operation(client: AsyncClient, wallet_uuid: UUID):
    """Операция пополнения кошелька"""

    async with async_session_maker() as session:
        wallet = Wallet(id=wallet_uuid, balance=0.00)
        session.add(wallet)
        await session.commit()

    # Выполняем операцию пополнения
    response = await client.post(
        f"/api/v1/wallets/{wallet_uuid}/operation",
        json={
            "operation_type": "DEPOSIT",
            "amount": 1000.00,
        },
    )

    assert response.status_code == 200
    data = response.json()
    assert data["balance"] == "1000.00"
    assert data["amount"] == "1000.0"
    assert data["operation_type"] == "DEPOSIT"


@pytest.mark.asyncio
async def test_withdraw_operation(client: AsyncClient, wallet_uuid: UUID):
    """Операция снятия со счета"""

    # Создаем кошелек с начальным балансом
    async with async_session_maker() as session:
        wallet = Wallet(id=wallet_uuid, balance=5000.00)
        session.add(wallet)
        await session.commit()

    # Выполняем операцию снятия
    response = await client.post(
        f"/api/v1/wallets/{wallet_uuid}/operation",
        json={
            "operation_type": "WITHDRAW",
            "amount": 1000.00,
        },
    )

    assert response.status_code == 200
    data = response.json()
    assert data["balance"] == "4000.00"
    assert data["amount"] == "1000.0"


@pytest.mark.asyncio
async def test_insufficient_funds(client: AsyncClient, wallet_uuid: UUID):
    """Попытка снятия больше, чем на счете"""

    async with async_session_maker() as session:
        wallet = Wallet(id=wallet_uuid, balance=100.00)
        session.add(wallet)
        await session.commit()

    response = await client.post(
        f"/api/v1/wallets/{wallet_uuid}/operation",
        json={"operation_type": "WITHDRAW", "amount": 200.00},
    )
    assert response.status_code == 400
    assert "недостаточно средств" in response.json()["detail"].lower()


@pytest.mark.asyncio
async def test_invalid_amount(client: AsyncClient, wallet_uuid: UUID):
    """Отрицательная сумма операции"""

    async with async_session_maker() as session:
        wallet = Wallet(id=wallet_uuid, balance=1000.00)
        session.add(wallet)
        await session.commit()

    response = await client.post(
        f"/api/v1/wallets/{wallet_uuid}/operation",
        json={
            "operation_type": "DEPOSIT",
            "amount": -100.00,
        },
    )

    assert response.status_code == 422
