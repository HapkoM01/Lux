"""Формирование отчётов."""
from datetime import datetime
from typing import Optional

import pandas as pd

from src.utils import load_transactions


def spending_by_category_report(
    df: pd.DataFrame,
    category: str,
    end_date: Optional[str] = None
) -> Dict[str, Any]:
    """
    Траты по выбранной категории за последние 3 месяца
    (включая месяц end_date)
    """
    if end_date:
        end_dt = datetime.strptime(end_date, "%Y-%m-%d")
    else:
        end_dt = datetime.now()

    start_dt = end_dt.replace(day=1) - pd.DateOffset(months=2)

    mask = (
        (df["Дата операции"] >= start_dt) &
        (df["Дата операции"] <= end_dt) &
        (df["Категория"] == category) &
        (df["Сумма платежа"] < 0)
    )

    report_df = df[mask].copy()
    report_df["month"] = report_df["Дата операции"].dt.to_period("M")

    summary = report_df.groupby("month")["Сумма платежа"].sum().abs().to_dict()

    return {
        "category": category,
        "period": f"{start_dt.strftime('%Y-%m')} – {end_dt.strftime('%Y-%m')}",
        "total_spent": round(report_df["Сумма платежа"].sum().item() * -1, 2),
        "by_month": {str(k): round(v, 2) for k, v in summary.items()}
    }
