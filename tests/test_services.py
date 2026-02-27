import pytest
import pandas as pd

from src.services import investment_piggy_bank


@pytest.mark.parametrize("amounts, limit, expected_round_up", [
    ([178, 245, 312], 50, 65),
    ([1000, 1001, 999], 10, 10),
    ([47, 53], 100, 100),
])
def test_investment_piggy_bank_round_up_logic(amounts, limit, expected_round_up):
    transactions = [
        {"Дата операции": "2025-03-15", "Сумма операции": amt}
        for amt in amounts
    ]

    result = investment_piggy_bank("2025-03", transactions, limit=limit)
    assert result["total_invested_rub"] == pytest.approx(expected_round_up, abs=0.01)
    assert result["transaction_count"] == len(amounts)


def test_investment_piggy_bank_wrong_month():
    """Корректный месяц, но нет транзакций → возвращаем нули"""
    transactions = [{"Дата операции": "2025-04-10", "Сумма операции": 500}]
    result = investment_piggy_bank("2025-03", transactions, limit=50)

    assert "error" not in result
    assert result["total_invested_rub"] == 0.0
    assert result["transaction_count"] == 0


def test_investment_piggy_bank_no_operations_column():
    """Нет нужной колонки"""
    transactions = [{"Дата": "2025-03-01", "Сумма": 100}]
    result = investment_piggy_bank("2025-03", transactions, limit=50)
    assert result == {"error": "Отсутствует колонка 'Дата операции'"}


def test_investment_piggy_bank_invalid_month_format():
    """Некорректный месяц (13) → должен вернуть ошибку"""
    transactions = [{"Дата операции": "2025-03-15", "Сумма операции": 100}]
    result = investment_piggy_bank("2025-13", transactions)

    assert "error" in result
    assert "Неверный номер месяца" in result["error"] or "Некорректный формат" in result["error"]
