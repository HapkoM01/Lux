"""Бизнес-логика сервисов."""
from datetime import datetime
from typing import List, Dict, Any

import pandas as pd

from src.utils import load_transactions


def investment_piggy_bank(
    month: str,
    transactions: List[Dict[str, Any]],
    limit: int = 50,
) -> Dict[str, Any]:
    """
    Сервис «Инвесткопилка».
    Сколько бы накопилось при округлении до limit.
    """
    df = pd.DataFrame(transactions)

    if "Дата операции" not in df.columns:
        return {"error": "Отсутствует колонка 'Дата операции'"}

    try:
        df["Дата операции"] = pd.to_datetime(df["Дата операции"], errors="coerce")
        df = df.dropna(subset=["Дата операции"])

        year_str, month_str = month.split("-", 1)
        year = int(year_str)
        mon = int(month_str)

        if not (1 <= mon <= 12):
            raise ValueError(f"Неверный номер месяца: {mon}")

        df = df[
            (df["Дата операции"].dt.year == year) &
            (df["Дата операции"].dt.month == mon) &
            (df.get("Сумма операции", pd.Series([0])) > 0)
        ]

    except ValueError as ve:
        return {"error": f"Некорректный формат месяца или данных: {str(ve)}"}
    except Exception as e:
        return {"error": f"Неизвестная ошибка при обработке: {str(e)}"}

    total_round_up = 0
    for amount in df["Сумма операции"]:
        rounded = ((amount + limit - 1) // limit) * limit
        total_round_up += rounded - amount

    return {
        "month": month,
        "round_up_limit": limit,
        "total_invested_rub": round(total_round_up, 2),
        "transaction_count": len(df)
    }
