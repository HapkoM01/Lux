"""Функции для генерации JSON-ответов веб-страниц."""
import json
from datetime import datetime
from typing import Any, Dict

import pandas as pd

from src.utils import (
    get_currency_rate,
    get_greeting,
    get_stock_price,
    load_transactions,
    load_user_settings,
)


def main_page_view(date_time_str: str) -> Dict[str, Any]:
    """
    Главная страница.
    Принимает строку вида '2023-12-31 14:35:22'
    """
    try:
        dt = datetime.strptime(date_time_str, "%Y-%m-%d %H:%M:%S")
    except ValueError:
        dt = datetime.now()
        logging.warning("Некорректная дата → используется текущая")

    date_str = dt.strftime("%Y-%m-%d")

    df = load_transactions()
    df = df[df["Дата операции"] <= dt]

    # Только успешные расходы
    expenses = df[(df["Сумма платежа"] < 0) & (df["Статус"] == "OK")]

    # По картам
    cards = []
    for card_num, group in expenses.groupby("Номер карты"):
        total_spent = abs(group["Сумма платежа"].sum())
        cashback = int(total_spent // 100)  # 1 ₽ кэшбэк за каждые 100 ₽
        cards.append({
            "last_digits": str(card_num)[-4:],
            "total_spent_rub": round(total_spent, 2),
            "cashback": cashback
        })

    # Топ-5 транзакций по сумме
    top5 = expenses.sort_values("Сумма платежа").head(5)
    top_transactions = [
        {
            "date": row["Дата операции"].strftime("%d.%m.%Y"),
            "description": row["Описание"],
            "amount": abs(row["Сумма платежа"])
        }
        for _, row in top5.iterrows()
    ]

    # Курсы и акции
    settings = load_user_settings()
    currencies = {
        cur: get_currency_rate(cur, date_str)
        for cur in settings.get("user_currencies", [])
    }
    stocks = {
        stk: get_stock_price(stk, date_str)
        for stk in settings.get("user_stocks", [])
    }

    result = {
        "greeting": get_greeting(dt),
        "cards": cards,
        "top_transactions": top_transactions,
        "currencies_rates": currencies,
        "stocks_prices": stocks
    }

    return result


def get_main_page_json(date_time_str: str) -> str:
    """Удобная обёртка для вызова и получения JSON-строки."""
    data = main_page_view(date_time_str)
    return json.dumps(data, ensure_ascii=False, indent=2)
