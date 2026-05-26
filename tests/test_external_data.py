from unittest.mock import Mock, patch

from src.external_data import request_currency, request_stocks


@patch("src.external_data.currency_conversion")
def test_request_currency_multiple_currencies(mock_currency_conversion: Mock) -> None:
    """Тест функции "request_currency" для нескольких кодов валют."""
    # Настраиваем мок для currency_conversion
    mock_currency_conversion.return_value = {"rates": {"USD": 0.013, "EUR": 0.011, "GBP": 0.009}}

    # Вызываем тестируемую функцию
    result = request_currency(["USD", "EUR", "GBP"])

    # Проверяем результат
    expected = [
        {"currency": "USD", "rate": round(1 / 0.013, 2)},
        {"currency": "EUR", "rate": round(1 / 0.011, 2)},
        {"currency": "GBP", "rate": round(1 / 0.009, 2)},
    ]
    assert result == expected


@patch("src.external_data.stock_price_info")
def test_request_stocks_success(mock_stock_price_info: Mock) -> None:
    """Тест функции "request_stocks" для нескольких тикеров."""
    # Настраиваем мок для успешного ответа API
    mock_stock_price_info.side_effect = [
        {"Global Quote": {"05. price": "150.75"}},
        {"Global Quote": {"05. price": "25.50"}},
    ]

    tickers = ["AAPL", "GOOGL"]
    result = request_stocks(tickers)

    expected = [{"stock": "AAPL", "price": 150.75}, {"stock": "GOOGL", "price": 25.50}]
    assert result == expected
