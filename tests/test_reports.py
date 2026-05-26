import os
from unittest.mock import Mock, patch

import pandas as pd
import pytest

from src.reports import report_logger, spending_by_category, spending_by_weekday, spending_by_workday
from tests.conftest import REPORTS_FOLDER


def test_report_logger_default_filename_generation() -> None:
    """ Тест функции "report_logger" проверка генерации имени файла по умолчанию."""

    @report_logger()
    def test_function() -> str:
        return "success"

    result = test_function()

    # Проверяем результат функции
    assert result == "success"

    # Ищем созданный файл
    files = os.listdir(REPORTS_FOLDER)
    assert len(files) == 1
    assert files[0].startswith("report_test_function_")
    assert files[0].endswith(".log")


def test_report_logger_custom_filename() -> None:
    """ Тест функции "report_logger" использование кастомного имени файла."""
    custom_name = "custom_report.log"

    @report_logger(filename=custom_name)
    def test_function() -> int:
        return 42

    result = test_function()

    assert result == 42

    # Проверяем, что файл создан с правильным именем
    file_path = os.path.join(REPORTS_FOLDER, custom_name)
    assert os.path.exists(file_path)


def test_report_logger_function_arguments_logging() -> None:
    """ Тест функции "report_logger" логирование аргументов функции."""

    @report_logger()
    def sum_function(a: int, b: int, c: int = 0) -> int:
        return a + b + c

    sum_function(1, 2, c=3)

    # Читаем лог-файл
    files = os.listdir(REPORTS_FOLDER)
    log_file = os.path.join(REPORTS_FOLDER, files[0])

    with open(log_file, "r", encoding="utf-8") as f:
        content = f.read()

    # Проверяем логирование аргументов
    assert "args=(1, 2)" in content
    assert "kwargs={'c': 3}" in content
    assert "Результат: 6" in content


def test_report_logger_successful_execution_logging() -> None:
    """ Тест функции "report_logger" логирование успешного выполнения."""

    @report_logger()
    def success_function() -> dict:
        return {"status": "OK", "data": [1, 2, 3]}

    result = success_function()

    assert result["status"] == "OK"

    # Проверяем логи
    files = os.listdir(REPORTS_FOLDER)
    log_file = os.path.join(REPORTS_FOLDER, files[0])

    with open(log_file, "r", encoding="utf-8") as f:
        content = f.read()

    assert "Функция success_function выполнена успешно" in content
    assert "'data': [1, 2, 3]" in content


def test_report_logger_exception_logging() -> None:
    """ Тест функции "report_logger" логирование исключений."""

    @report_logger()
    def error_function() -> None:
        raise ValueError("Test error message")

    with pytest.raises(ValueError, match="Test error message"):
        error_function()

    # Проверяем логирование ошибки
    files = os.listdir(REPORTS_FOLDER)
    log_file = os.path.join(REPORTS_FOLDER, files[0])

    with open(log_file, "r", encoding="utf-8") as f:
        content = f.read()

    assert "Ошибка в функции error_function" in content
    assert "Test error message" in content

    # Проверяем наличие трассировки стека (Traceback)
    assert "Traceback (most recent call last):" in content
    assert "ValueError: Test error message" in content


def test_report_logger_multiple_functions_different_loggers() -> None:
    """ Тест функции "report_logger" разные функции используют разные логгеры."""

    @report_logger()
    def func_a() -> str:
        return "A"

    @report_logger()
    def func_b() -> str:
        return "B"

    func_a()
    func_b()

    # Проверяем создание двух разных файлов
    files = os.listdir(REPORTS_FOLDER)
    assert len(files) == 2
    assert any("func_a" in f for f in files)
    assert any("func_b" in f for f in files)


@patch("src.reports.filter_spending_for_tree_months")
def test_spending_by_category_with_mock(mock_filter: Mock, test_data: pd.DataFrame) -> None:
    """ Тест функции "spending_by_category" функция вызывается корректно"""
    # Настраиваем мок: он должен вернуть DataFrame с одной транзакцией
    mock_result = pd.DataFrame({"Дата платежа": ["01.03.2024"], "Сумма платежа": [-100.0], "Категория": ["Транспорт"]})
    mock_filter.return_value = mock_result

    # Вызываем тестируемую функцию
    result = spending_by_category(test_data, "Транспорт", "01.04.2024")

    # Проверяем, что мок был вызван с правильными параметрами
    mock_filter.assert_called_once_with(test_data, "01.04.2024")

    # Проверяем результат
    assert len(result) == 1
    assert result["Категория"].iloc[0] == "Транспорт"
    assert result["Сумма платежа"].iloc[0] == -100.0


@patch("src.reports.filter_spending_for_tree_months")
def test_spending_by_weekday(mock_filter: Mock, test_data: pd.DataFrame) -> None:
    """ Тест функции "spending_by_weekday" корректность вызова и результата"""
    # Подготавливаем данные для мока
    mock_input = test_data.copy()
    mock_input["Дата платежа"] = pd.to_datetime(mock_input["Дата платежа"], format="%d.%m.%Y")
    mock_filter.return_value = mock_input

    # Вызываем тестируемую функцию
    result = spending_by_weekday(test_data, "15.01.2024")

    # Проверяем, что мок был вызван с правильными параметрами
    mock_filter.assert_called_once_with(test_data, "15.01.2024")

    # Проверяем структуру результата
    assert isinstance(result, pd.DataFrame)
    assert list(result.columns) == ["День недели", "Средние траты"]
    assert len(result) == 7

    # Проверяем порядок дней недели
    expected_order = ["Понедельник", "Вторник", "Среда", "Четверг", "Пятница", "Суббота", "Воскресенье"]
    assert list(result["День недели"]) == expected_order


@patch("src.reports.filter_spending_for_tree_months")
def test_spending_by_workday(mock_filter: Mock, test_data: pd.DataFrame) -> None:
    """ Тест функции "spending_by_workday" корректность вызова и результата"""
    # Подготавливаем данные для мока
    mock_input = test_data.copy()
    mock_input["Дата платежа"] = pd.to_datetime(mock_input["Дата платежа"], format="%d.%m.%Y")
    mock_filter.return_value = mock_input

    # Вызываем тестируемую функцию
    result = spending_by_workday(test_data, "15.01.2024")

    # Проверяем, что мок был вызван с правильными параметрами
    mock_filter.assert_called_once_with(test_data, "15.01.2024")

    # Проверяем структуру результата
    assert isinstance(result, pd.DataFrame)
    assert list(result.columns) == ["Тип дня", "Средние траты"]
    assert len(result) == 2  # Два типа дней: рабочие и выходные

    # Проверяем наличие обоих типов дней
    day_types = set(result["Тип дня"])
    assert day_types == {"Рабочие дни", "Выходные дни"}
