import datetime
import pytest
from unittest.mock import patch, MagicMock

from src.utils import (
    get_greeting,
    get_currency_rate,
    get_stock_price,
    load_user_settings,
    load_transactions,
)


def test_get_greeting_morning():
    dt = datetime.datetime(2025, 1, 1, 9, 0)
    assert get_greeting(dt) == "Доброе утро"


def test_get_greeting_day():
    dt = datetime.datetime(2025, 1, 1, 14, 30)
    assert get_greeting(dt) == "Добрый день"


def test_get_greeting_evening():
    dt = datetime.datetime(2025, 1, 1, 19, 15)
    assert get_greeting(dt) == "Добрый вечер"


def test_get_greeting_night():
    dt = datetime.datetime(2025, 1, 1, 2, 45)
    assert get_greeting(dt) == "Доброй ночи"


@patch("src.utils.requests.get")
def test_get_currency_rate_success(mock_get):
    mock_response = mock_get.return_value
    mock_response.json.return_value = {
        "rates": {"RUB": 92.5}
    }
    rate = get_currency_rate("USD", "2025-02-01")
    assert rate == 92.5


@patch("src.utils.requests.get")
def test_get_currency_rate_failure(mock_get):
    mock_get.side_effect = Exception("API error")
    rate = get_currency_rate("EUR", "2025-02-01")
    assert rate == 0.0


@patch("src.utils.os.getenv")
@patch("src.utils.RESTClient")
def test_get_stock_price_success(mock_restclient, mock_getenv):
    # Имитируем наличие API-ключа
    mock_getenv.return_value = "fake-api-key-for-test"

    # Настраиваем мок результата API
    mock_client_instance = mock_restclient.return_value
    mock_agg = MagicMock(close=100.0)
    mock_client_instance.get_aggs.return_value = [mock_agg]  # список из одного аггрегата

    # Вызов
    price = get_stock_price("AAPL", "2020-05-20")

    # Проверки
    assert price == 100.0
    mock_getenv.assert_called_once_with("POLYGON_API_KEY")
    mock_client_instance.get_aggs.assert_called_once_with(
        "AAPL",
        1,
        "day",
        "2020-05-20",
        "2020-05-20",
        adjusted=True,
    )


@patch("src.utils.os.getenv")
def test_get_stock_price_no_api_key(mock_getenv):
    mock_getenv.return_value = None
    price = get_stock_price("MSFT", "2025-02-10")
    assert price == 0.0


def test_load_user_settings_exists(tmp_path, monkeypatch):
    settings_file = tmp_path / "user_settings.json"
    settings_file.write_text('{"user_currencies": ["USD", "EUR"], "user_stocks": ["AAPL", "GOOGL"]}')
    def fake_open(*args, **kwargs):
        if args[0] == "user_settings.json":
            return settings_file.open(*args[1:], **kwargs)
        return open(*args, **kwargs)
    monkeypatch.setattr("builtins.open", fake_open)
    settings = load_user_settings()
    assert settings["user_currencies"] == ["USD", "EUR"]
    assert settings["user_stocks"] == ["AAPL", "GOOGL"]


def test_load_user_settings_missing_returns_default(tmp_path, monkeypatch):
    def fake_open(*args, **kwargs):
        if args[0] == "user_settings.json":
            raise FileNotFoundError("No file")
        return open(*args, **kwargs)
    monkeypatch.setattr("builtins.open", fake_open)
    settings = load_user_settings()
    assert settings == {"user_currencies": [], "user_stocks": []}


@patch("src.utils.os.getenv")
def test_get_stock_price_no_key_logs_warning(mock_getenv, caplog):
    mock_getenv.return_value = None

    price = get_stock_price("TSLA", "2025-01-15")

    assert price == 0.0
    assert "Нет ключа Polygon API" in caplog.text


@patch("src.utils.os.getenv")
@patch("src.utils.RESTClient")
def test_get_stock_price_api_exception_returns_zero(mock_restclient, mock_getenv, caplog):
    mock_getenv.return_value = "fake-key"
    mock_restclient.return_value.get_aggs.side_effect = Exception("API timeout")

    price = get_stock_price("MSFT", "2025-02-10")

    assert price == 0.0
    assert "Ошибка получения цены" in caplog.text
