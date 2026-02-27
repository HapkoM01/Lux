"""Вспомогательные функции для работы с данными и API."""
import os
import json
import logging
from datetime import datetime
from typing import Any, Dict, List, Optional

import pandas as pd
import requests
from dotenv import load_dotenv
from polygon import RESTClient

load_dotenv()

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s - %(levelname)s - %(message)s"
)

def load_transactions() -> pd.DataFrame:
    """Загружает транзакции из Excel-файла."""
    try:
        df = pd.read_excel("data/operations.xlsx")
        df["Дата операции"] = pd.to_datetime(df["Дата операции"], format="%d.%m.%Y %H:%M:%S", errors="coerce")
        df["Дата платежа"] = pd.to_datetime(df["Дата платежа"], format="%d.%m.%Y", errors="coerce")
        return df.dropna(subset=["Дата операции"])
    except Exception as e:
        logging.error(f"Ошибка загрузки данных: {e}")
        raise


def load_user_settings() -> Dict[str, List[str]]:
    """Загружает настройки пользователя."""
    try:
        with open("user_settings.json", encoding="utf-8") as f:
            return json.load(f)
    except Exception as e:
        logging.error(f"Ошибка загрузки настроек: {e}")
        return {"user_currencies": [], "user_stocks": []}


def get_greeting(dt: datetime) -> str:
    """Возвращает приветствие в зависимости от времени суток."""
    hour = dt.hour
    if 5 <= hour < 12:
        return "Доброе утро"
    if 12 <= hour < 18:
        return "Добрый день"
    if 18 <= hour < 23:
        return "Добрый вечер"
    return "Доброй ночи"


def get_currency_rate(currency: str, date: str) -> float:
    """Получает курс валюты к рублю на указанную дату (пример с бесплатным API)."""
    try:
        # Можно заменить на polygon, exchangerate-api и т.д.
        url = f"https://api.exchangerate.host/{date}?base={currency}&symbols=RUB"
        resp = requests.get(url, timeout=10)
        data = resp.json()
        return round(data["rates"]["RUB"], 2)
    except Exception:
        logging.warning(f"Не удалось получить курс {currency} на {date}")
        return 0.0


def get_stock_price(ticker: str, date: str) -> float:
    """Получает цену акции на указанную дату через Polygon (требуется ключ)."""
    api_key = os.getenv("POLYGON_API_KEY")
    if not api_key:
        logging.warning("Нет ключа Polygon API")
        return 0.0

    client = RESTClient(api_key)
    try:
        aggs = client.get_aggs(ticker, 1, "day", date, date, adjusted=True)
        if aggs:
            return round(aggs[0].close, 2)
        return 0.0
    except Exception as e:
        logging.warning(f"Ошибка получения цены {ticker}: {e}")
        return 0.0
