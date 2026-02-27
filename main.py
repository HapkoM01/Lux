import json
from src.views import get_main_page_json
from src.services import investment_piggy_bank
from src.reports import spending_by_category_report
from src.utils import load_transactions

if __name__ == "__main__":
    # Пример главной страницы
    print("=== Главная страница ===")
    print(get_main_page_json("2023-12-15 14:30:00"))
    print()

    # Пример сервиса Инвесткопилка
    print("=== Инвесткопилка ===")
    df = load_transactions()
    trans_list = df.to_dict("records")
    print(json.dumps(
        investment_piggy_bank("2023-11", trans_list, limit=50),
        ensure_ascii=False,
        indent=2
    ))
    print()

    # Пример отчёта
    print("=== Траты по категории ===")
    print(json.dumps(
        spending_by_category_report(df, "Кафе", "2023-12-31"),
        ensure_ascii=False,
        indent=2
    ))
