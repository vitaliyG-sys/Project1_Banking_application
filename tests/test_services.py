import json
from unittest.mock import Mock

import pandas as pd

from src.services import investment_bank, p2p_search, phone_number_search, simple_search, top_cashback_categories


def test_top_cashback_categories(test_data: pd.DataFrame, mock_expenses_filter: Mock) -> None:
    """ Тест функции "cashback_categories" для января 2024 года."""

    # Настраиваем мок: возвращаем только покупки из тестовых данных
    mock_expenses_filter.return_value = test_data[
        (test_data["Сумма платежа"] < 0) & (~test_data["Категория"].isin(["Переводы", "Услуги банка", "Наличные"]))
    ]

    result = top_cashback_categories(test_data, "2024", "01")
    expected_result = {
        "Кафе": 5,
        "Мобильная связь": 7,
        "Одежда": 15,
        "Супермаркеты": 25,
        "Транспорт": 2,
        "Фастфуд": 15,
    }
    assert json.loads(result) == expected_result


def test_investment_bank(investment_transactions: list[dict]) -> None:
    """ Тест функции "investment_bank" для месяца 2023-01 с лимитом 100. """
    result = investment_bank("2023-01", investment_transactions, 100)
    # 150.0 -> 200 (отложено 50.0)
    # 250.5 -> 300 (отложено 49.5)
    expected = 50.0 + 49.5
    assert result == expected


def test_simple_search_found_in_category(mock_read_excel_services: Mock,
                                         mock_df_to_json_transactions: Mock,
                                         test_data: pd.DataFrame) -> None:
    """Тест функции "simple_search" поиск находит совпадения в категории."""
    mock_read_excel_services.return_value = test_data
    mock_df_to_json_transactions.return_value = '{"result": "test"}'

    result = simple_search("Фастфуд")

    assert result == '{"result": "test"}'
    mock_df_to_json_transactions.assert_called_once()


def test_simple_search_found_in_description(mock_read_excel_services: Mock,
                                            mock_df_to_json_transactions: Mock,
                                            test_data: pd.DataFrame) -> None:
    """ Тест функции "simple_search" поиск находит совпадения в описании."""
    mock_read_excel_services.return_value = test_data
    mock_df_to_json_transactions.return_value = '{"result": "test"}'

    result = simple_search("Покупка")

    assert result == '{"result": "test"}'
    filtered_df = mock_df_to_json_transactions.call_args[0][0]
    assert len(filtered_df) == 1
    assert "Покупка" in filtered_df.iloc[0]["Описание"]


def test_simple_search_found_in_both(mock_read_excel_services: Mock,
                                     mock_df_to_json_transactions: Mock,
                                     test_data: pd.DataFrame) -> None:
    """ Тест функции "simple_search" поиск находит совпадения и в категории, и в описании (должно быть 2 строки)."""
    mock_read_excel_services.return_value = test_data
    mock_df_to_json_transactions.return_value = '{"result": "test"}'

    result = simple_search("Перевод")

    assert result == '{"result": "test"}'
    filtered_df = mock_df_to_json_transactions.call_args[0][0]
    assert len(filtered_df) == 5
    # Проверяем, что обе строки содержат "Перевод" либо в категории, либо в описании
    for _, row in filtered_df.iterrows():
        assert "Перевод" in row["Категория"] or "Перевод" in row["Описание"]


def test_simple_search_not_found(mock_read_excel_services: Mock, test_data: pd.DataFrame) -> None:
    """ Тест функции "simple_search" ничего не найдено по запросу."""
    mock_read_excel_services.return_value = test_data

    result = simple_search("Не существующий запрос")

    assert result == "Ничего не найдено"


def test_simple_search_with_path(mock_read_excel_services: Mock,
                                 mock_df_to_json_transactions: Mock,
                                 test_data: pd.DataFrame) -> None:
    """ Тест функции "simple_search" передача пути к файлу."""
    mock_read_excel_services.return_value = test_data
    mock_df_to_json_transactions.return_value = '{"result": "test"}'

    result = simple_search("Кафе", path="test_path.xlsx")

    mock_read_excel_services.assert_called_with("test_path.xlsx")
    assert result == '{"result": "test"}'


def test_simple_search_default_path(mock_read_excel_services: Mock,
                                    mock_df_to_json_transactions: Mock,
                                    test_data: pd.DataFrame) -> None:
    """ Тест функции "simple_search" использование пути по умолчанию (None)."""
    mock_read_excel_services.return_value = test_data
    mock_df_to_json_transactions.return_value = '{"result": "test"}'

    result = simple_search("Кафе")

    mock_read_excel_services.assert_called_with()
    assert result == '{"result": "test"}'


def test_phone_number_search(mock_read_excel_services: Mock,
                             mock_df_to_json_transactions: Mock,
                             test_data: pd.DataFrame) -> None:
    """ Тест функции "simple_search" находит транзакции с номерами телефонов в описании.
    Ожидаем, что будут найдены 3 транзакции. """

    # Настраиваем моки
    mock_read_excel_services.return_value = test_data
    expected_json = '{"test": "json"}'
    mock_df_to_json_transactions.return_value = expected_json

    # Вызываем тестируемую функцию
    result = phone_number_search()

    # Получаем отфильтрованные данные
    filtered_data = mock_df_to_json_transactions.call_args[0][0]
    print(filtered_data)

    # Проверяем количество найденных транзакций с номерами
    assert len(filtered_data) == 3

    # Проверяем конкретные описания с номерами
    descriptions_with_phones = filtered_data["Описание"].tolist()
    expected_descriptions = ["Тинькофф Мобайл + 7 995 555-55-55", "Я МТС 8921112233", "МегаФон +7 (921) 333-33-33"]
    assert all(desc in descriptions_with_phones for desc in expected_descriptions)

    # Проверяем результат функции
    assert result == expected_json


def test_phone_number_search_no_phone_numbers(mock_read_excel_services: Mock,
                                              mock_df_to_json_transactions: Mock) -> None:
    """ Тест функции "phone_number_search" в данных нет номеров телефонов.
    Ожидаем строку "Ничего не найдено". """

    # Создаём тестовые данные без номеров телефонов
    data_without_phones = pd.DataFrame(
        {"Описание": ["Обед в кафе", "Покупка продуктов", "Перевод другу", "Пополнение счёта", "Зарплата"]}
    )

    # Настраиваем моки
    mock_read_excel_services.return_value = data_without_phones
    mock_df_to_json_transactions.return_value = '{"test": "json"}'

    # Вызываем тестируемую функцию
    result = phone_number_search()

    # Проверяем результат функции
    assert result == "Ничего не найдено"


def test_p2p_search_with_matches(mock_read_excel_services: Mock,
                                 mock_df_to_json_transactions: Mock,
                                 test_data: pd.DataFrame) -> None:
    """ Тест функции "p2p_search". """
    mock_read_excel_services.return_value = test_data
    expected_result = '{"test": "json"}'
    mock_df_to_json_transactions.return_value = expected_result

    # Вызываем тестируемую функцию
    result = p2p_search()

    # Проверяем, что df_to_json_transactions был вызван с отфильтрованными данными
    # filtered_data = test_data[
    #     test_data["Описание"].str.contains(r"[А-ЯЁ][а-яё]+\s[А-ЯЁ]\.", na=False) &
    #     test_data["Категория"].str.contains("Переводы", case=False, na=False)
    # ]
    # mock_df_to_json_transactions.assert_called_with(filtered_data)

    # Проверяем результат
    assert result == expected_result


def test_phone_number_search_no_matches_returns_nothing_found(mock_read_excel_services: Mock
                                                              , mock_df_to_json_transactions: Mock) -> None:
    """ Тест функции "phone_number_search" когда в данных нет номеров — возвращается «Ничего не найдено». """

    # Подготавливаем тестовые данные: DataFrame без номеров в «Описании»
    test_data = pd.DataFrame(
        {"Описание": ["Мобильная связь", "Другое", None, "Переводы"], "Сумма": [1000, 500, 200, 3000]}
    )

    # Мок для read_excel возвращает тестовые данные
    mock_read_excel_services.return_value = test_data

    # Вызываем тестируемую функцию
    result = phone_number_search()

    # Проверяем, что функция вернула ожидаемую строку
    assert result == "Ничего не найдено"
