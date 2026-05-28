import json
from datetime import datetime
from unittest.mock import patch, Mock

import pandas as pd
from dateutil.relativedelta import relativedelta

from src.processing import (cash_receipts, df_to_cards_list, df_to_json_transactions, df_to_top_transactions,
                            expenses_filter, expenses_info, filter_by_date, filter_spending_for_tree_months,
                            transactions_for_investment_bank)


def test_filter_by_date_month(test_data: pd.DataFrame) -> None:
    """ Тест функции "filter_by_date" фильтрация по месяцу (январь 2023)."""
    result = filter_by_date("31.01.2023", "M", test_data)
    assert len(result) == 3
    assert result["Сумма платежа"].tolist() == [-150.0, -250.5, 300.03]


def test_filter_by_date_week(test_data: pd.DataFrame) -> None:
    """ Тест функции "filter_by_date" фильтрация по неделе (неделя с 23.01.2023 по 29.01.2023)."""
    result = filter_by_date("25.01.2023", "W", test_data)
    assert len(result) == 0


def test_filter_by_date_year(test_data: pd.DataFrame) -> None:
    """ Тест функции "filter_by_date" фильтрация по году (2023)."""
    result = filter_by_date("31.12.2023", "Y", test_data)
    assert len(result) == 6
    assert result["Сумма платежа"].tolist() == [-150.0, -250.5, 300.03, -430.0, 400.05, 500.0]


def test_filter_by_date_all(test_data: pd.DataFrame) -> None:
    """ Тест функции "filter_by_date" режима ALL — все данные."""
    result = filter_by_date("01.01.2024", "ALL", test_data)
    assert len(result) == 8
    assert result["Сумма платежа"].tolist() == [-200.0, -150.0, -250.5, 300.03, -430.0, 400.05, 500.0, 500.6]


def test_filter_by_date_data_none(test_data: pd.DataFrame) -> None:
    """ Тест функции "filter_by_date" когда data=None, функция вызывает read_excel()."""
    with patch("src.processing.read_excel", return_value=test_data) as mock_read:
        result = filter_by_date("31.01.2023", "M", data=None)
        mock_read.assert_called_once()
        assert len(result) == 3
        assert result["Сумма платежа"].tolist() == [-150.0, -250.5, 300.03]


def test_filter_spending_for_tree_months_basic_functionality(test_data: pd.DataFrame) -> None:
    """ Тест функции "filter_spending_for_tree_months". """

    # Тестируем с конкретной датой
    result = filter_spending_for_tree_months(test_data, "20.06.2024")

    # Ожидаемый период: 15.04.2024 — 20.06.2024
    expected_dates = ["15.04.2024", "20.05.2024", "05.06.2024"]
    expected_amounts = [-200, -300, -400, -550.25]

    assert len(result) == 4
    assert list(result["Сумма платежа"]) == expected_amounts
    # Проверяем, что все даты в результате входят в ожидаемый диапазон
    result_dates_str = result["Дата платежа"].dt.strftime("%d.%m.%Y").to_list()
    for date in expected_dates:
        assert date in result_dates_str


def test_filter_spending_for_tree_months_no_date(test_data: pd.DataFrame, mocker: Mock) -> None:
    """ Тест функции "filter_spending_for_tree_months" если date_to не указана, используется текущая дата."""
    mock_now = datetime(2024, 6, 15)
    mocker.patch("datetime.datetime", mock_now)

    result = filter_spending_for_tree_months(test_data)

    expected_start = mock_now - relativedelta(months=3)
    assert (result["Дата платежа"] >= expected_start).all()
    assert (result["Дата платежа"] <= mock_now).all()


def test_df_to_cards_list_multiple_cards(test_data: pd.DataFrame) -> None:
    """ Тест функции "df_to_cards_list" с несколькими картами в DataFrame."""
    result = df_to_cards_list(test_data)

    assert len(result) == 8

    # Карта *3496
    card1 = next(card for card in result if card["last_digits"] == "3496")
    assert card1["total_spent"] == 550.0
    assert card1["cashback"] == 30.0

    # Карта *3456
    card2 = next(card for card in result if card["last_digits"] == "3456")
    assert card2["total_spent"] == 250.5
    assert card2["cashback"] == 25.0

    # Карта *7654
    card3 = next(card for card in result if card["last_digits"] == "7654")
    assert card3["total_spent"] == 200.0
    assert card3["cashback"] == 0.0

    # Карта *2269
    card4 = next(card for card in result if card["last_digits"] == "2269")
    assert card4["total_spent"] == 0.0  # Только пополнение (положительная сумма)
    assert card4["cashback"] == 0.0

    # Карта *2222
    card5 = next(card for card in result if card["last_digits"] == "2222")
    assert card5["total_spent"] == 300.0
    assert card5["cashback"] == 40.0

    # Карта *3457
    card6 = next(card for card in result if card["last_digits"] == "3457")
    assert card6["total_spent"] == 100.0
    assert card6["cashback"] == 0.0


def test_df_to_top_transactions(test_data: pd.DataFrame) -> None:
    """ Тест функции "df_to_top_transactions" проверяем, что функция возвращает 5 элементов (head по умолчанию)"""
    result = df_to_top_transactions(test_data)
    assert len(result) == 5
    assert isinstance(result, list)
    assert all(isinstance(item, dict) for item in result)


def test_df_to_top_transactions_correct_data_types(test_data: pd.DataFrame) -> None:
    """ Тест функции "df_to_top_transactions" проверяем типы данных в возвращаемых словарях"""
    result = df_to_top_transactions(test_data)
    for item in result:
        assert isinstance(item["date"], str)
        assert isinstance(item["amount"], float)
        assert isinstance(item["category"], str)
        assert isinstance(item["description"], str)


def test_cash_receipts_multiple_transfers(test_data: pd.DataFrame) -> None:
    """ Тест функции "cash_receipts" несколько операций с категорией 'Переводы' и положительной суммой платежа."""

    result = cash_receipts(test_data)
    expected_items = [{"category": "Переводы", "amount": 500}, {"category": "Переводы", "amount": 751}]
    assert result["total_amount"] == 1251
    assert len(result["main"]) == 2
    assert all(item in result["main"] for item in expected_items)


def test_expenses_info(test_data: pd.DataFrame) -> None:
    """ Тест функции "expenses_info". """
    result = expenses_info(test_data)

    # Рассчитываем ожидаемую общую сумму расходов, суммируем только отрицательные значения.
    expected_total = 200 + 150 + 250 + 100 + 430 + 200 + 300 + 400 + 551 + 128

    # Извлекаем категории из основной группы расходов
    main_categories = [item["category"] for item in result["main"]]
    expected_categories = [
        "Кафе",
        "Мобильная связь",
        "Мобильная связь",
        "Мобильная связь",
        "Одежда",
        "Супермаркеты",
        "Транспорт",
        "Фастфуд",
    ]

    # Извлекаем категории из группы переводов и снятия наличных
    transfer_categories = [item["category"] for item in result["transfers_and_cash"]]
    expected_transfer_categories = ["Переводы", "Переводы"]

    # Извлекаем суммы из основной группы расходов
    main_amounts = [item["amount"] for item in result["main"]]
    expected_amounts = [200, 150, 250, 430, 200, 400, 550, 128]

    # Извлекаем суммы из группы переводов и снятия наличных
    transfer_amounts = [item["amount"] for item in result["transfers_and_cash"]]
    expected_transfer_amounts = [100, 300]  # Суммы переводов

    assert result["total_amount"] == expected_total
    assert sorted(main_categories) == sorted(expected_categories)
    assert transfer_categories == expected_transfer_categories
    assert main_amounts == expected_amounts
    assert transfer_amounts == expected_transfer_amounts


def test_expenses_filter(test_data: pd.DataFrame) -> None:
    """ Тест функции "expenses_filter" проверка фильтрации покупок."""
    result = expenses_filter(test_data)

    # Ожидаемые категории покупок после фильтрации
    expected_categories = [
        "Мобильная связь",
        "Фастфуд",
        "Супермаркеты",
        "Мобильная связь",
        "Транспорт",
        "Одежда",
        "Кафе",
        "Мобильная связь",
    ]
    actual_categories = result["Категория"].tolist()

    # Проверяем, что остались только покупки (отрицательные суммы)
    assert all(result["Сумма платежа"] < 0)

    # Проверяем исключение категорий
    assert "Переводы" not in actual_categories
    assert "Услуги банка" not in actual_categories
    assert "Наличные" not in actual_categories

    # Проверяем наличие только ожидаемых категорий
    for category in actual_categories:
        assert category in expected_categories

    # Проверяем количество записей
    assert len(result) == 8


def test_transactions_for_investment_bank(tmp_path: Mock, test_data: pd.DataFrame) -> None:
    """ Тест функции "transactions_for_investment_bank" проверка преобразования данных."""

    # Сохраняем тестовые данные во временный файл
    test_file = tmp_path / "test_transactions.xlsx"
    test_data.to_excel(test_file, index=False)

    result = transactions_for_investment_bank(str(test_file))

    # Проверяем тип результата
    assert isinstance(result, list)

    # Проверяем структуру каждого элемента
    for item in result:
        assert isinstance(item, dict)
        assert "date" in item
        assert "amount" in item

    # Проверяем формат даты (YYYY-MM-DD)
    for item in result:
        date_parts = item["date"].split("-")
        assert len(date_parts) == 3
        assert len(date_parts[0]) == 4  # год
        assert len(date_parts[1]) == 2  # месяц
        assert len(date_parts[2]) == 2  # день

    # Проверяем соответствие сумм
    filtered_data = expenses_filter(test_data)
    expected_amounts = filtered_data["Сумма операции с округлением"].tolist()
    actual_amounts = [item["amount"] for item in result]

    assert actual_amounts == expected_amounts

    # Проверяем количество элементов (должно быть 5 после фильтрации)
    assert len(result) == 8


def test_df_to_json_transactions_basic(test_data: pd.DataFrame) -> None:
    """ Тест функции "df_to_json". """
    result = df_to_json_transactions(test_data)
    parsed_result = json.loads(result)

    assert isinstance(parsed_result, list)
    assert len(parsed_result) == 15
    assert "index" in parsed_result[0]
    assert "date" in parsed_result[0]
    assert "cardNumber" in parsed_result[0]
