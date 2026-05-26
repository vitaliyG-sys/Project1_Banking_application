import calendar
import json
import math
import os
import re
from datetime import datetime
from typing import Any, Dict, List

import pandas as pd

from src.processing import df_to_json_transactions, expenses_filter, filter_by_date
from src.utils import read_excel

operations_path = os.path.join(os.path.dirname(__file__), "..", "data", "operations.xlsx")


def top_cashback_categories(data: pd.DataFrame, year: str, month: str) -> str:
    """Функция для анализа, какие категории были наиболее выгодными
    для выбора в качестве категорий повышенного кешбэка.
     Принимает на вход: Data - DataFrame,
      year - год в формате "YYYY" (str).
      month - месяц в формате "DD" (str).
     Возвращает JSON-ответ:
    Анализ, сколько на каждой категории можно заработать кешбэка в указанном месяце года.
    {"Категория операции - 1": Сумма кэшбэка за период (int),
     "Категория операции - 2": Сумма кэшбэка за период (int),
    ...}
    """

    # Получаем последний день месяца.
    _, num_days = calendar.monthrange(int(year), int(month))
    date_to = datetime(int(year), int(month), num_days, 23, 59, 59).strftime("%d.%m.%Y")

    # Фильтруем DataFrame по полученной дате.
    filtered_data_by_date = filter_by_date(date_to, data=data)

    # Фильтруем DataFrame, оставляем только покупки.
    expenses_data = expenses_filter(filtered_data_by_date)

    # Расчет предполагаемого кэшбэка.
    expenses_data["Кэшбэк"] = expenses_data["Кэшбэк"].fillna(expenses_data["Сумма операции с округлением"] / 100)

    # Создаем словарь с результатами.
    result = expenses_data.groupby("Категория")["Кэшбэк"].sum().sort_values(ascending=False).astype(int).to_dict()
    return json.dumps(result, ensure_ascii=False, indent=4)


def investment_bank(month: str, transactions: List[Dict[str, Any]], limit: int) -> float:
    """Функция принимает на вход аргументы:
    month - месяц, для которого рассчитывается отложенная сумма (строка в формате 'YYYY-MM').
    transactions - список словарей, содержащий информацию о транзакциях, в которых содержатся следующие поля:
        дата операции "date" - дата, когда произошла транзакция (строка в формате 'YYYY-MM-DD').
        Сумма операции "amount" - сумма транзакции в оригинальной валюте (число).
        limit - предел, до которого нужно округлять суммы операций (целое число).
     Возвращает сумму, которую удалось бы отложить в «Инвесткопилку»."""
    result = 0

    for transaction in transactions:
        if transaction["date"][:7] == month:
            result += (math.ceil(transaction["amount"] / limit) * limit) - transaction["amount"]

    return round(result, 2)


def simple_search(key: str, path: str | None = None) -> str:
    """Функция для поиска. Пользователь передает строку для поиска, возвращается JSON-ответ со всеми транзакциями,
    содержащими запрос в описании или категории."""
    if not path:
        data = read_excel()
    else:
        data = read_excel(path)

    mask = data["Категория"].str.contains(key, case=False, na=False) | data["Описание"].str.contains(
        key, case=False, na=False
    )

    filtered_data = data[mask]

    if filtered_data.empty:
        return "Ничего не найдено"
    else:
        return df_to_json_transactions(filtered_data)


def phone_number_search() -> str:
    """Функция принимает путь к файлу .xlsx и возвращает JSON со всеми транзакциями,
    содержащими в описании мобильные номера."""
    data = read_excel()

    pattern = r"\+?[-\s]?\(?(\d{3})\)?[-\s]?(\d{3})[-\s]?(\d{2})[-\s]?(\d{2})"
    compiled_pattern = re.compile(pattern)

    mask = [bool(compiled_pattern.search(str(x))) if pd.notna(x) else False for x in data["Описание"]]
    filtered_data = data[mask]

    if filtered_data.empty:
        return "Ничего не найдено"
    else:
        return df_to_json_transactions(filtered_data)


def p2p_search() -> str:
    """Функция для поиска. Пользователь передает строку для поиска, возвращается JSON со всеми транзакциями,
    которые относятся к переводам физлицам."""
    data = read_excel()

    pattern = r"[А-ЯЁ][а-яё]+\s[А-ЯЁ]\."
    mask = data["Описание"].str.contains(pattern, na=False) & data["Категория"].str.contains(
        "Переводы", case=False, na=False
    )
    filtered_data = data[mask]

    return df_to_json_transactions(filtered_data)
