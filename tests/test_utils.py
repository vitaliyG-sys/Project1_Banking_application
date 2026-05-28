from unittest.mock import Mock, patch

import pandas as pd

from src.utils import currency_conversion, get_json_file, read_excel, stock_price_info


def test_read_excel_with_valid_path(test_data: pd.DataFrame) -> None:
    """ Тест функции "read_excel" для проверки считывания по указанному пути."""
    with patch("pandas.read_excel", return_value=test_data) as mock_read:
        result = read_excel("test_path.xlsx")
        mock_read.assert_called_once_with("test_path.xlsx")
        pd.testing.assert_frame_equal(result, test_data)


def test_read_excel_no_path_provided() -> None:
    """ Тест функции "read_excel" для проверки считывания если путь не передан."""
    default_path = "data/operations.xlsx"
    with patch("os.path.join", return_value=default_path), patch(
        "pandas.read_excel", return_value=pd.DataFrame()
    ) as mock_read:
        read_excel()
        mock_read.assert_called_once_with(default_path)


def test_read_excel_file_not_found() -> None:
    """ Тест функции "read_excel" при отсутствии файла функция возвращает пустой DataFrame."""
    with patch("pandas.read_excel", side_effect=FileNotFoundError("File not found")), patch("builtins.print"):
        result = read_excel("nonexistent.xlsx")
        assert isinstance(result, pd.DataFrame)
        assert result.empty


def test_read_excel_empty_file() -> None:
    """ Тест функции "read_excel" если файл пуст, функция возвращает пустой DataFrame."""
    with patch("pandas.read_excel", return_value=pd.DataFrame()) as mock_read:
        result = read_excel("empty.xlsx")
        mock_read.assert_called_once_with("empty.xlsx")
        assert result.empty


def test_get_json_file_valid_file(temp_json_file: str) -> None:
    """ Тест функции "get_json_file" корректно считывает данные из валидного JSON‑файла."""
    result = get_json_file(temp_json_file)
    expected_data = {"user_currencies": ["USD", "EUR"], "user_stocks": ["AAPL", "AMZN", "GOOGL", "MSFT", "TSLA"]}
    assert result == expected_data


def test_get_json_file_not_found() -> None:
    """ Тест функции "get_json_file" для несуществующего файла — должен вернуть пустой словарь."""
    nonexistent_path = "nonexistent_file.json"
    result = get_json_file(nonexistent_path)
    assert result == {}
    assert isinstance(result, dict)


def test_get_json_file_empty_file(empty_json_file: str) -> None:
    """ Тест функции "get_json_file" чтения пустого JSON-файла — должен вернуть пустой словарь."""
    result = get_json_file(empty_json_file)
    assert result == {}
    assert isinstance(result, dict)


def test_get_json_file_invalid_json(invalid_json_file: str) -> None:
    """ Тест функции "get_json_file" чтения файла с некорректным JSON — должен вернуть пустой словарь."""
    result = get_json_file(invalid_json_file)
    assert result == {}
    assert isinstance(result, dict)


def test_currency_conversion_success() -> None:
    """ Тест функции "currency_conversion" успешное получение курса валюты"""
    with patch("os.getenv", return_value="test_api_key"), patch("requests.get") as mock_get:
        # Настраиваем mock для успешного ответа
        mock_response = Mock()
        mock_response.status_code = 200
        mock_response.json.return_value = {
            "success": True,
            "base": "USD",
            "date": "2023-10-01",
            "rates": {"RUB": 95.5},
        }
        mock_get.return_value = mock_response

        result = currency_conversion("RUB", "USD")

        # Проверяем, что запрос был сделан с правильными параметрами
        mock_get.assert_called_once_with(
            "https://api.apilayer.com/exchangerates_data/latest",
            headers={"apikey": "test_api_key"},
            params={"symbols": "RUB", "base": "USD"},
            timeout=10,
        )

        # Проверяем результат
        assert result["success"] is True
        assert result["base"] == "USD"
        assert "RUB" in result["rates"]


def test_currency_conversion_api_error() -> None:
    """ Тест функции "currency_conversion" обработка ошибки от API (не 200 статус)"""
    with patch("os.getenv", return_value="test_api_key"), patch("requests.get") as mock_get:
        mock_response = Mock()
        mock_response.status_code = 401
        mock_response.json.return_value = {"error": "Invalid API key"}
        mock_get.return_value = mock_response

        result = currency_conversion("USD")

        # Проверяем, что функция возвращает пустой словарь при ошибке
        assert result == {}


def test_currency_conversion_request_exception() -> None:
    """ Тест функции "currency_conversion" обработка исключений при запросе (например, нет интернета)"""
    with patch("os.getenv", return_value="test_api_key"), patch(
        "requests.get", side_effect=Exception("Нет подключения")
    ):
        result = currency_conversion("USD")

        # Проверяем, что функция возвращает пустой словарь при исключении
        assert result == {}


def test_stock_price_info_successful_request() -> None:
    """ Тест функции "stock_price_info" успешный запрос с корректным ответом от API."""
    TEST_TICKER = "IBM"

    mock_response = Mock()
    mock_response.status_code = 200
    mock_response.json.return_value = {
        "Global Quote": {"01. symbol": "IBM", "05. price": "145.23", "07. latest trading day": "2023-10-15"}
    }

    with patch("requests.get", return_value=mock_response):
        result = stock_price_info(TEST_TICKER)

    assert isinstance(result, dict)
    assert "Global Quote" in result
    assert result["Global Quote"]["01. symbol"] == "IBM"


def test_stock_price_info_api_error_status_code() -> None:
    """ Тест функции "stock_price_info" обработка ошибок API (не 200 статус код)."""
    TEST_TICKER = "IBM"

    mock_response = Mock()
    mock_response.status_code = 404
    mock_response.json.return_value = {"Error Message": "Invalid API call"}

    with patch("requests.get", return_value=mock_response):
        result = stock_price_info(TEST_TICKER)

    assert result == {}


def test_stock_price_info_connection_error() -> None:
    """ Тест функции "stock_price_info" обработка ошибок подключения (например, нет интернета)."""
    TEST_TICKER = "IBM"

    with patch("requests.get", side_effect=Exception("Нет подключения")):
        result = stock_price_info(TEST_TICKER)

    assert result == {}
