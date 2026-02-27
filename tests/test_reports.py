import datetime
import pandas as pd
import pytest

from src.reports import spending_by_category_report


@pytest.fixture
def transactions_df():
    dates = pd.date_range("2025-11-01", periods=8, freq="7D")
    data = {
        "Дата операции": dates,
        "Категория": ["Кафе", "Транспорт", "Продукты", "Кафе", "Транспорт", "Кафе", "Доход", "Кафе"],
        "Сумма платежа": [-1200, -3400, -8500, -1800, -2900, -950, 65000, -2100]
    }
    return pd.DataFrame(data)


def test_spending_by_category_report_3months(transactions_df):
    result = spending_by_category_report(transactions_df, "Кафе", "2026-02-20")

    assert result["category"] == "Кафе"
    assert "2025-12 – 2026-02" in result["period"] or "2025-11 – 2026-02" in result["period"]
    # Ожидаем сумму трат по кафе в периоде: 950 + 2100 = 3050 (предыдущие перед периодом)
    assert abs(result["total_spent"] - 3050) < 1


def test_spending_by_category_report_no_date_uses_today(transactions_df, monkeypatch):
    class FakeDatetime:
        @staticmethod
        def now():
            return datetime.datetime(2026, 2, 23)

    monkeypatch.setattr("src.reports.datetime", FakeDatetime)
    result = spending_by_category_report(transactions_df, "Транспорт")
    assert "total_spent" in result
    assert isinstance(result["by_month"], dict)
