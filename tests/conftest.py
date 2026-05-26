import json
import os
import shutil
import tempfile
from typing import Generator
from unittest.mock import patch

import pandas as pd
import pytest

REPORTS_FOLDER = os.path.join(os.path.dirname(__file__), "..", "reports")


@pytest.fixture
def mock_read_excel_views() -> Generator:
    """Фикстура для мокинга функции read_excel и тестирования функций в модуле views."""
    with patch("src.views.read_excel") as mock:
        yield mock


@pytest.fixture
def mock_read_excel_services() -> Generator:
    """Фикстура для мокинга функции read_excel и тестирования функций в модуле services."""
    with patch("src.services.read_excel") as mock:
        yield mock


@pytest.fixture
def mock_df_to_cards_list() -> Generator:
    """Фикстура для мокинга функции df_to_cards_list."""
    with patch("src.views.df_to_cards_list") as mock:
        yield mock


@pytest.fixture
def mock_df_to_json_transactions() -> Generator:
    """Фикстура для мокинга функции df_to_json_transactions."""
    with patch("src.services.df_to_json_transactions") as mock:
        yield mock


@pytest.fixture
def mock_df_to_top_transactions() -> Generator:
    """Фикстура для мокинга функции df_to_top_transactions."""
    with patch("src.views.df_to_top_transactions") as mock:
        yield mock


@pytest.fixture
def mock_request_currency() -> Generator:
    """Фикстура для мокинга функции request_currency."""
    with patch("src.views.request_currency") as mock:
        yield mock


@pytest.fixture
def mock_request_stocks() -> Generator:
    """Фикстура для мокинга функции request_stocks."""
    with patch("src.views.request_stocks") as mock:
        yield mock


@pytest.fixture(autouse=True)
def mock_user_settings_info() -> Generator:
    """Фикстура для мокинга функции user_settings_info."""
    with patch("src.views.user_settings_info", {"user_currencies": ["USD", "EUR"], "user_stocks": ["AAPL", "GOOGL"]}):
        yield


@pytest.fixture(autouse=True)
def cleanup_reports() -> Generator:
    """Очищает папку reports после каждого теста."""
    yield
    if os.path.exists(REPORTS_FOLDER):
        shutil.rmtree(REPORTS_FOLDER)


@pytest.fixture
def mock_expenses_filter() -> Generator:
    """Фикстура для мокинга функции expenses_filter."""
    with patch("src.services.expenses_filter") as mock:
        yield mock


@pytest.fixture
def test_data() -> pd.DataFrame:
    """Тестовые данные DataFrame."""
    return pd.DataFrame(
        {
            "Дата операции": [
                "18.11.2021 21:15:27",
                "01.01.2023 10:30:00",
                "15.01.2023 14:15:30",
                "31.01.2023 09:45:15",
                "02.02.2023 08:30:12",
                "05.02.2023 16:20:45",
                "20.03.2023 11:10:20",
                "01.01.2024 08:05:55",
                "01.03.2024 12:35:25",
                "01.07.2024 18:40:10",
                "15.04.2024 22:50:35",
                "20.05.2024 07:25:40",
                "05.06.2024 13:12:50",
                "10.06.2024 15:33:22",
                "17.12.2024 17:32:04",
            ],
            "Дата платежа": [
                "19.11.2021",
                "01.01.2023",
                "15.01.2023",
                "31.01.2023",
                "02.02.2023",
                "05.02.2023",
                "20.03.2023",
                "01.01.2024",
                "01.03.2024",
                "01.07.2024",
                "15.04.2024",
                "20.05.2024",
                "05.06.2024",
                "10.06.2024",
                "17.12.2024",
            ],
            "Номер карты": [
                None,
                "*3496",
                "*3456",
                "*7654",
                None,
                "*7654",
                "*2269",
                "*2222",
                "*3457",
                "*1111",
                "*7654",
                "*2222",
                "*3496",
                "*9999",
                None,
            ],
            "Статус": [
                "OK",
                "OK",
                "OK",
                "OK",
                "OK",
                "OK",
                "OK",
                "OK",
                "OK",
                "OK",
                "OK",
                "OK",
                "OK",
                "OK",
                "OK",
            ],
            "Сумма операции": [
                -200,
                -150.00,
                -250.50,
                300.03,
                -430,
                400.05,
                500.00,
                500.60,
                -100.00,
                750.75,
                -200.00,
                -300.00,
                -400.00,
                -550.25,
                -128,
            ],
            "Валюта операции": [
                "RUB",
                "RUB",
                "RUB",
                "RUB",
                "RUB",
                "RUB",
                "RUB",
                "RUB",
                "RUB",
                "RUB",
                "RUB",
                "RUB",
                "RUB",
                "RUB",
                "RUB",
            ],
            "Сумма платежа": [
                -200,
                -150.00,
                -250.50,
                300.03,
                -430,
                400.05,
                500.00,
                500.60,
                -100.00,
                750.75,
                -200.00,
                -300.00,
                -400.00,
                -550.25,
                -128,
            ],
            "Валюта платежа": [
                "RUB",
                "RUB",
                "RUB",
                "RUB",
                "RUB",
                "RUB",
                "RUB",
                "RUB",
                "RUB",
                "RUB",
                "RUB",
                "RUB",
                "RUB",
                "RUB",
                "RUB",
            ],
            "Кэшбэк": [None, 15, 25, None, None, None, None, None, None, 20, None, 40, 15, None, None],
            "Категория": [
                "Мобильная связь",
                "Фастфуд",
                "Супермаркеты",
                "Другое",
                "Мобильная связь",
                "Пополнения",
                "Переводы",
                "Доход",
                "Переводы",
                "Переводы",
                "Транспорт",
                "Переводы",
                "Одежда",
                "Кафе",
                "Мобильная связь",
            ],
            "MCC": [
                None,
                "5814",
                "5411",
                "4900",
                None,
                None,
                None,
                "3211",
                None,
                None,
                "4131",
                None,
                "5651",
                "7512",
                None,
            ],
            "Описание": [
                "Тинькофф Мобайл + 7 995 555-55-55",
                "Обед в кафе",
                "Покупка продуктов",
                "Перевод на карту",
                "Я МТС 8921112233",
                "Пополнение счёта",
                "Перевод на карту",
                "Зарплата",
                "Андрей Х.",
                "Перевод Кредитная карта",
                "Оплата проезда",
                "Дмитрий Д.",
                "Новая куртка",
                "Кофе с собой",
                "МегаФон +7 (921) 333-33-33",
            ],
            "Бонусы (включая кэшбэк)": [
                0.00,
                2.00,
                3.50,
                0.00,
                0.00,
                0.00,
                0.00,
                0.00,
                0.00,
                0.00,
                0.00,
                0.00,
                4.00,
                8.25,
                0.00,
            ],
            "Округление на инвесткопилку": [
                0.00,
                0.00,
                0.00,
                0.00,
                0.00,
                0.00,
                0.00,
                0.00,
                0.00,
                0.00,
                0.00,
                0.00,
                0.00,
                0.00,
                0.00,
            ],
            "Сумма операции с округлением": [
                200.00,
                150.00,
                250.50,
                300.03,
                430,
                400.05,
                500.00,
                500.60,
                100.00,
                750.75,
                200.00,
                300.00,
                400.00,
                550.25,
                128,
            ],
        }
    )


@pytest.fixture
def user_settings_test() -> str:
    """Тестовые данные замена файла user_settings.json."""
    return json.dumps({"user_currencies": ["USD", "EUR"], "user_stocks": ["AAPL", "AMZN", "GOOGL", "MSFT", "TSLA"]})


@pytest.fixture
def temp_json_file(user_settings_test: str) -> Generator:
    """Фикстура для создания временного JSON‑файла."""
    with tempfile.NamedTemporaryFile(mode="w", suffix=".json", delete=False, encoding="utf-8") as temp_file:
        temp_file.write(user_settings_test)
        temp_path = temp_file.name
    yield temp_path
    # удаляем временный файл после теста
    os.unlink(temp_path)


@pytest.fixture
def empty_json_file() -> Generator:
    """Фикстура для создания пустого JSON‑файла."""
    with tempfile.NamedTemporaryFile(mode="w", suffix=".json", delete=False, encoding="utf-8") as temp_file:
        temp_path = temp_file.name
    yield temp_path
    os.unlink(temp_path)


@pytest.fixture
def invalid_json_file() -> Generator:
    """Фикстура для создания файла с некорректным JSON."""
    with tempfile.NamedTemporaryFile(mode="w", suffix=".json", delete=False, encoding="utf-8") as temp_file:
        temp_file.write("{invalid json}")
        temp_path = temp_file.name
    yield temp_path
    os.unlink(temp_path)


@pytest.fixture
def investment_transactions() -> list[dict]:
    """Фикстура для транзакций к функции investment_bank"""
    return [
        {"date": "2023-01-01", "amount": 150.0},
        {"date": "2023-01-15", "amount": 250.5},
        {"date": "2024-04-15", "amount": 200.0},
        {"date": "2024-06-05", "amount": 400.0},
        {"date": "2024-06-10", "amount": 550.25},
    ]
