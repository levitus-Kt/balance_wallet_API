"""Тесты конкурентности"""

import asyncio
from uuid import UUID

import pytest
from httpx import AsyncClient

from app.database import async_session_maker
from app.main import app
from app.models import Wallet


@pytest.mark.asyncio
async def test_concurrent_deposits(client: AsyncClient, wallet_uuid: UUID):
    """
    Несколько параллельных пополнений.
    10 параллельных запросов по 100. Итог должен быть строго 1000.
    """

    app.dependency_overrides.clear()
    # Инициализируем кошелек с 0 балансом
    async with async_session_maker() as session:
        wallet = Wallet(id=wallet_uuid, balance=0.00)
        session.add(wallet)
        await session.commit()

    num_operations = 10
    amount = 100.00
    expected_balance = f"{amount * num_operations:.2f}"

    tasks = [
        client.post(
            f"/api/v1/wallets/{wallet_uuid}/operation",
            json={
                "operation_type": "DEPOSIT",
                "amount": amount,
            },
        )
        for _ in range(num_operations)
    ]

    # Запускаем 10 запросов одновременно
    responses = await asyncio.gather(*tasks)

    # Все операции должны быть успешны
    for response in responses:
        assert response.status_code == 200

    response = await client.get(f"/api/v1/wallets/{wallet_uuid}")
    assert response.status_code == 200
    assert response.json()["balance"] == expected_balance


@pytest.mark.asyncio
async def test_concurrent_withdrawals(client: AsyncClient, wallet_uuid: UUID):
    """
    Несколько параллельных снятий.
    10 параллельных запросов по 100. Итог должен быть строго -1000.
    """

    start_balance = 5000.00
    app.dependency_overrides.clear()

    # Инициализируем кошелек с 0 балансом
    async with async_session_maker() as session:
        wallet = Wallet(id=wallet_uuid, balance=start_balance)
        session.add(wallet)
        await session.commit()

    num_operations = 10
    amount = 100.00
    expected_balance = f"{start_balance - (amount * num_operations):.2f}"

    tasks = [
        client.post(
            f"/api/v1/wallets/{wallet_uuid}/operation",
            json={
                "operation_type": "WITHDRAW",
                "amount": amount,
            },
        )
        for _ in range(num_operations)
    ]

    # Запускаем 10 запросов одновременно
    responses = await asyncio.gather(*tasks)

    # Все операции должны быть успешны
    for response in responses:
        assert response.status_code == 200

    response = await client.get(f"/api/v1/wallets/{wallet_uuid}")
    assert response.status_code == 200
    assert response.json()["balance"] == expected_balance


@pytest.mark.asyncio
async def test_concurrent_mixed_operations(client: AsyncClient, wallet_uuid: UUID):
    """Смешанные параллельные операции"""

    start_balance = 5000.0
    app.dependency_overrides.clear()

    async with async_session_maker() as session:
        wallet = Wallet(id=wallet_uuid, balance=start_balance)
        session.add(wallet)
        print(session)
        await session.commit()

    num_deposits = 5
    num_withdrawals = 3
    amount = 100.00
    expected_balance = (
        f"{start_balance + (num_deposits * amount) - (num_withdrawals * amount):.2f}"
    )

    # 5 депозитов по 100 и 3 снятия по 100
    deposit_tasks = [
        client.post(
            f"/api/v1/wallets/{wallet_uuid}/operation",
            json={
                "operation_type": "DEPOSIT",
                "amount": amount,
            },
        )
        for _ in range(num_deposits)
    ]

    withdraw_tasks = [
        client.post(
            f"/api/v1/wallets/{wallet_uuid}/operation",
            json={
                "operation_type": "WITHDRAW",
                "amount": amount,
            },
        )
        for _ in range(num_withdrawals)
    ]

    all_tasks = deposit_tasks + withdraw_tasks
    responses = await asyncio.gather(*all_tasks)

    for response in responses:
        assert response.status_code == 200

    # Проверяем финальный баланс
    response = await client.get(f"/api/v1/wallets/{wallet_uuid}")
    assert response.status_code == 200

    assert response.json()["balance"] == expected_balance
