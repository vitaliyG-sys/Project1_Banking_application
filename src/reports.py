import functools
import logging
import os
from datetime import datetime
from typing import Any, Callable, Optional

import pandas as pd

from src.processing import filter_spending_for_tree_months


def report_logger(filename: str | None = None) -> Callable:
    """
    Декоратор для записи результатов функций‑отчётов в файл с использованием FileHandler.

    Позволяет динамически менять файл логов для каждого вызова.
    """

    def report_decorator(func: Callable) -> Callable:
        @functools.wraps(func)
        def wrapper(*args: Any, **kwargs: Any) -> Any:
            # Определяем имя файла.
            if filename is None:
                target_filename = f"report_{func.__name__}_{datetime.now().strftime('%Y-%m-%d_%H-%M-%S')}.log"
            else:
                target_filename = filename

            # Формируем путь к папке reports в корне проекта. Создаём папку, если её нет.
            reports_folder = os.path.join(os.path.dirname(__file__), "..", "reports")
            os.makedirs(reports_folder, exist_ok=True)

            # Полный путь к файлу лога.
            full_path = os.path.join(reports_folder, target_filename)

            # Создаём логгер.
            logger = logging.getLogger(f"ReportLogger_{func.__name__}")
            logger.setLevel(logging.INFO)

            # Очищаем существующие обработчики.
            logger.handlers.clear()

            # Создаём обработчик файла.
            file_handler = logging.FileHandler(full_path, mode="w", encoding="utf-8")
            file_handler.setLevel(logging.INFO)

            # Форматтер.
            formatter = logging.Formatter("%(asctime)s - %(name)s - %(levelname)s - %(message)s")
            file_handler.setFormatter(formatter)

            # Добавляем обработчик к логгеру.
            logger.addHandler(file_handler)

            try:
                logger.info(f"Запуск функции {func.__name__} с аргументами: args={args}, kwargs={kwargs}")
                result = func(*args, **kwargs)
                logger.info(f"Функция {func.__name__} выполнена успешно. Результат: {result}")
                return result
            except Exception as e:
                logger.error(f"Ошибка в функции {func.__name__}: {str(e)}", exc_info=True)
                raise
            finally:
                # Удаляем обработчик и закрываем его.
                logger.removeHandler(file_handler)
                file_handler.close()

        return wrapper

    return report_decorator


def spending_by_category(transactions: pd.DataFrame, category: str, date: Optional[str] = None) -> pd.DataFrame:
    """Функция принимает на вход DataFrame с транзакциями, название категории и опциональную дату
    в формате "DD.MM.YYYY".
    Если дата не передана, то берется текущая дата.
    Возвращает траты по заданной категории за последние три месяца (от переданной даты)."""
    # Получаем траты за последние три месяца.
    filtered_df = filter_spending_for_tree_months(transactions, date)

    # Фильтруем по указанной категории.
    filtered_data = filtered_df[filtered_df.Категория == category]

    return filtered_data


def spending_by_weekday(transactions: pd.DataFrame, date: Optional[str] = None) -> pd.DataFrame:
    """
    Функция принимает на вход:
     DataFrame с транзакциями,
     опциональную дату в формате "DD.MM.YYYY" (str).
    Если дата не передана, то берется текущая дата.
    Функция возвращает средние траты в каждый из дней недели за последние три месяца (от переданной даты).
    """
    # Получаем траты за последние три месяца.
    filtered_df = filter_spending_for_tree_months(transactions, date)

    # Добавляем колонку с днями недели.
    filtered_df.insert(1, "День недели", filtered_df["Дата платежа"].dt.day_name(locale="ru_RU"))

    # Определяем порядок дней.
    weekdays_order = ["Понедельник", "Вторник", "Среда", "Четверг", "Пятница", "Суббота", "Воскресенье"]

    # Выводим среднее значение на каждый день по дням недели, сортируем по порядку.
    average_by_date = (
        filtered_df.groupby("День недели")["Сумма операции с округлением"].mean().round(2).reindex(weekdays_order)
    )

    # Создаем DataFrame.
    dataframe = average_by_date.reset_index().rename(columns={"Сумма операции с округлением": "Средние траты"})

    return dataframe


def spending_by_workday(transactions: pd.DataFrame, date: Optional[str] = None) -> pd.DataFrame:
    """
    Функция принимает на вход:
     DataFrame с транзакциями,
     опциональную дату в формате "DD.MM.YYYY" (str).
    Если дата не передана, то берется текущая дата.
    Функция выводит средние траты в рабочий и в выходной день за последние три месяца (от переданной даты).
    """
    # Получаем траты за последние три месяца.
    filtered_df = filter_spending_for_tree_months(transactions, date)

    # Определяем, является ли день рабочим (пн–пт) или выходным (сб–вс).
    filtered_df["Тип дня"] = filtered_df["Дата платежа"].dt.dayofweek.apply(
        lambda x: "Рабочие дни" if x < 5 else "Выходные дни"
    )

    # Группируем по типу дня и считаем среднее значение трат.
    result = (
        filtered_df.groupby("Тип дня", as_index=False)
        .agg({"Сумма операции с округлением": "mean"})
        .rename(columns={"Сумма операции с округлением": "Средние траты"})
    ).round(2)

    return result
