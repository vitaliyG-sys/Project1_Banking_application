import json
import os
from datetime import datetime
from typing import Any

import pandas as pd

from src.external_data import request_currency, request_stocks
from src.processing import cash_receipts, df_to_cards_list, df_to_top_transactions, expenses_info, filter_by_date
from src.utils import get_json_file, read_excel

operations_path = os.path.join(os.path.dirname(__file__), "..", "data", "operations.xlsx")
user_settings_path = os.path.join(os.path.dirname(__file__), "..", "user_settings.json")
user_settings_info = get_json_file(user_settings_path)


def main_views(date_to: str) -> str:
    """Главная функция, принимающая на вход строку с датой и временем в формате YYYY-MM-DD HH:MM:SS,
    возвращает JSON-ответ."""

    result: dict[str, Any] = {}

    def greeting(hour: int) -> str:
        """Функция, в зависимости от текущего времени "hour", возвращает приветствие."""
        if 0 <= hour < 6:
            return "Доброй ночи"
        elif 6 <= hour < 12:
            return "Доброе утро"
        elif 12 <= hour < 18:
            return "Добрый день"
        else:
            return "Добрый вечер"

    # Формирование запроса для приветствия с учетом текущего часа.
    current_date = datetime.now()
    greet = greeting(current_date.hour)

    # Получаем DataFrame.
    operations_df = read_excel()  # Без аргумента read_excel открывает "operations.xlsx".

    # Фильтруем DataFrame по дате.
    end_date = datetime.strptime(date_to, "%Y-%m-%d %H:%M:%S")
    operations_df["Дата операции"] = pd.to_datetime(
        operations_df["Дата операции"], format="%d.%m.%Y %H:%M:%S", errors="coerce"
    ).copy()
    sorted_data_by_date = operations_df[operations_df["Дата операции"] <= end_date]

    # Формирование информации для ключа "cards".
    cards = df_to_cards_list(sorted_data_by_date)

    # Формирование информации для ключа "top_transactions".
    top = df_to_top_transactions(sorted_data_by_date)

    # Формирование информации для ключа "currency_rates".
    currencies = user_settings_info["user_currencies"]
    currency_rates = request_currency(currencies)

    # Формирование информации для ключа "stock_prices".
    stock_tickers = user_settings_info["user_stocks"]
    stock_prices = request_stocks(stock_tickers)

    # Заполнение словаря результатами.
    result["greeting"] = greet
    result["cards"] = cards
    result["top_transactions"] = top
    result["currency_rates"] = currency_rates
    result["stock_prices"] = stock_prices

    return json.dumps(result, ensure_ascii=False, indent=4)


def events(date_to: str, data_range: str = "M") -> str:
    """ Принимает на вход строку с датой в формате "DD.MM.YY" и второй и второй необязательный параметр — диапазон данных.
     По умолчанию диапазон равен одному месяцу (с начала месяца, на который выпадает дата. По саму дату):
    "W" - неделя, на которую приходится дата.
    "M" - месяц, на который приходится дата.
    "Y" - год, на который приходится дата.
    "ALL" - все данные до указанной даты.
     Возвращает JSON-ответ. """

    # Получаем отфильтрованный по дате DataFrame.
    sorted_data_by_date = filter_by_date(date_to, data_range)
    print(sorted_data_by_date)

    # Формирование информации для ключа "transfers_and_cash".
    expenses = expenses_info(sorted_data_by_date)

    # Формирование информации для ключа "income".
    income = cash_receipts(sorted_data_by_date)

    # Формирование информации для ключа "currency_rates".
    currencies = user_settings_info["user_currencies"]
    currency_rates = request_currency(currencies)

    # Формирование информации для ключа "stock_prices".
    stock_tickers = user_settings_info["user_stocks"]
    stock_prices = request_stocks(stock_tickers)

    result: dict[str, Any] = {
        "expenses": expenses,
        "income": income,
        "currency_rates": currency_rates,
        "stock_prices": stock_prices,
    }
    return json.dumps(result, ensure_ascii=False, indent=4)
