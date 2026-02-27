import datetime
from unittest.mock import patch

import pandas as pd
import pytest

from src.views import main_page_view


@pytest.fixture
def sample_transactions_df():
    data = {
        "Дата операции": pd.to_datetime([
            "2025-02-01 10:15:00",
            "2025-02-05 14:30:00",
            "2025-02-10 09:20:00",
            "2025-02-20 18:45:00"
        ]),
        "Номер карты": ["*1234", "*1234", "*5678", "*1234"],
        "Сумма платежа": [-2500, -1800, 50000, -3200],
        "Статус": ["OK", "OK", "OK", "OK"],
        "Описание": ["Кафе", "Супермаркет", "Зарплата", "Транспорт"],
        "Категория": ["Кафе", "Продукты", "Доход", "Транспорт"]
    }
    return pd.DataFrame(data)


@patch("src.views.load_transactions")
@patch("src.views.load_user_settings")
@patch("src.views.get_currency_rate")
@patch("src.views.get_stock_price")
def test_main_page_view_basic(
    mock_stock_price,
    mock_currency_rate,
    mock_load_user_settings,
    mock_load_transactions,
    sample_transactions_df,
):
    # Настраиваем возвращаемые значения
    mock_load_transactions.return_value = sample_transactions_df.copy()
    mock_load_user_settings.return_value = {
        "user_currencies": ["USD"],
        "user_stocks": ["AAPL"]
    }
    mock_currency_rate.return_value = 95.4
    mock_stock_price.return_value = 428.15

    # Вызываем функцию
    result = main_page_view("2025-02-21 12:00:00")

    # Проверки
    assert result["greeting"] == "Добрый день"
    assert len(result["cards"]) == 1
    assert result["cards"][0]["last_digits"] == "1234"
    assert result["cards"][0]["total_spent_rub"] == 7500.0
    assert result["cards"][0]["cashback"] == 75
    assert len(result["top_transactions"]) == 3
    assert result["currencies_rates"]["USD"] == 95.4
    assert result["stocks_prices"]["AAPL"] == 428.15
