import json
from datetime import datetime
from unittest.mock import Mock, patch

import pandas as pd
import pytest

from src.views import events, main_views


@pytest.mark.parametrize(
    "test_time,expected_greeting",
    [
        (datetime(2026, 1, 1, 0, 0, 0), "Доброй ночи"),
        (datetime(2023, 1, 1, 8, 0, 0), "Доброе утро"),
        (datetime(2023, 1, 1, 14, 0, 0), "Добрый день"),
        (datetime(2023, 1, 1, 20, 0, 0), "Добрый вечер"),
    ],
)
def test_main_views(
    test_time: datetime,
    expected_greeting: str,
    mock_read_excel_views: Mock,
    mock_df_to_cards_list: Mock,
    mock_df_to_top_transactions: Mock,
    mock_request_currency: Mock,
    mock_request_stocks: Mock
) -> None:
    """Тест функции "main_views". """
    with patch("src.views.datetime") as mock_datetime:
        mock_datetime.now.return_value = test_time
        mock_datetime.strptime = datetime.strptime

        # Общие моки для всех тестов
        mock_read_excel_views.return_value = pd.DataFrame({"Дата операции": ["01.01.2023 10:00:00"]})
        mock_df_to_cards_list.return_value = [{"card": "test"}]
        mock_df_to_top_transactions.return_value = [{"transaction": "test"}]
        mock_request_currency.return_value = {"USD": 90, "EUR": 100}
        mock_request_stocks.return_value = {"AAPL": 150, "GOOGL": 2500}

        result = main_views("2023-01-01 23:59:59")
        parsed_result = json.loads(result)

        assert parsed_result["greeting"] == expected_greeting


@pytest.mark.parametrize(
    "date_to,data_range,expected_expenses,expected_income",
    [
        ("15.05.24", "M", {"total": 1000}, {"total": 2000}),
        ("15.05.24", "W", {"weekly_total": 500}, {"weekly_income": 800}),
        ("15.05.24", "Y", {"yearly_total": 12000}, {"yearly_income": 24000}),
        ("15.05.24", "ALL", {"all_time_total": 50000}, {"all_time_income": 100000}),
    ],
)
@patch("src.views.request_currency")
@patch("src.views.request_stocks")
@patch("src.views.cash_receipts")
@patch("src.views.expenses_info")
@patch("src.views.filter_by_date")
def test_events(
    mock_filter_by_date: Mock,
    mock_expenses_info: Mock,
    mock_cash_receipts: Mock,
    mock_request_currency: Mock,
    mock_request_stocks: Mock,
    date_to: str,
    data_range: str,
    expected_expenses: dict,
    expected_income: dict,
) -> None:
    """Тест функции "events" """
    # Настраиваем моки
    mock_filter_by_date.return_value = Mock()
    mock_expenses_info.return_value = expected_expenses
    mock_cash_receipts.return_value = expected_income
    mock_request_currency.return_value = {"USD": 90, "EUR": 100}
    mock_request_stocks.return_value = {"AAPL": 150, "GOOGL": 2500}

    # Вызываем тестируемую функцию
    result = events(date_to, data_range)

    # Проверяем, что filter_by_date вызван с правильными параметрами
    mock_filter_by_date.assert_called_with(date_to, data_range)

    # Парсим JSON и проверяем содержимое
    parsed_result = json.loads(result)
    assert parsed_result["expenses"] == expected_expenses
    assert parsed_result["income"] == expected_income
    assert parsed_result["stock_prices"] == {"USD": 90, "EUR": 100}
    assert parsed_result["currency_rates"] == {"AAPL": 150, "GOOGL": 2500}
