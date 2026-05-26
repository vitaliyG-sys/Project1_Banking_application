from datetime import datetime, timedelta
from typing import Optional

import pandas as pd
from dateutil.relativedelta import relativedelta
from pandas import DataFrame

from src.utils import read_excel


def filter_by_date(date_to: str, data_range: str = "M", data: Optional[pd.DataFrame] = None) -> pd.DataFrame:
    """Функция принимает путь к файлу .xlsx, даты начала в формате "DD-MM-YYYY" и код начала поиска.
    Возвращает отфильтрованный DataFrame по указанным датам."""

    if data is None:
        operations_df = read_excel()
    else:
        operations_df = data
    # Преобразуем строку в datetime.
    end_date = datetime.strptime(date_to, "%d.%m.%Y")

    if data_range == "W":
        # Начало недели (понедельник).
        first_weekday = end_date - timedelta(days=end_date.weekday())
        start_date = first_weekday.replace(hour=0, minute=0, second=0)
    elif data_range == "M":
        # Начало месяца.
        start_date = end_date.replace(day=1, hour=0, minute=0, second=0)
    elif data_range == "Y":
        # Начало года.
        start_date = end_date.replace(month=1, day=1, hour=0, minute=0, second=0)
    else:
        # Самая ранняя возможная дата. "ALL"
        start_date = datetime.min

    # Конвертируем значения в колонке "Дата операции" в объекты datetime.
    operations_df["Дата платежа"] = pd.to_datetime(
        operations_df["Дата платежа"], format="%d.%m.%Y", errors="coerce"
    ).copy()
    # Сортируем DataFrame по датам от (start_date) и до (end_date).
    filtered_df = operations_df[
        (operations_df["Дата платежа"] >= start_date) & (operations_df["Дата платежа"] <= end_date)
    ]

    return filtered_df


def filter_spending_for_tree_months(data: DataFrame, date_to: str | None = None) -> DataFrame:
    """Функция принимает DataFrame и опционально дату окончания поиска (если не указана, берет текущую дату).
    Возвращает DataFrame с тратами за последние три месяца от указанной даты."""
    # Фильтруем DataFrame, оставляем только траты.
    expenses_data = data[data["Сумма платежа"] < 0].copy()

    # Задаем конечную дату.
    if date_to is None:
        end_date = datetime.now()
    else:
        end_date = datetime.strptime(date_to, "%d.%m.%Y")

    # Задаем начальную дату.
    start_date = end_date - relativedelta(months=3)

    # Преобразуем столбец "Дата платежа" в формат datetime.
    expenses_data["Дата платежа"] = pd.to_datetime(expenses_data["Дата платежа"], format="%d.%m.%Y", errors="coerce")

    # Фильтрация по дате.
    filtered_df = expenses_data[
        (expenses_data["Дата платежа"] >= start_date) & (expenses_data["Дата платежа"] <= end_date)
    ]

    return filtered_df


def df_to_cards_list(df: pd.DataFrame) -> list | list[dict]:
    """Функция принимает DataFrame, возвращает список словарей:
    [{"last_digits": Последние 4 цифры номера карты (str),
      "total_spent": Сумма потраченных средств (float),
      "cashback": Сумма кэшбэка (float)},
      ...]."""
    result: list = []

    sort_by_cards = df.groupby("Номер карты")
    for card_number, card_data in sort_by_cards:
        if card_number:
            last_digits = str(card_number)[-4:]
            card_info = {"last_digits": last_digits, "total_spent": 0, "cashback": 0}

            # Суммируем расходы (отрицательные суммы)
            payment_sum = (abs(x) for x in card_data["Сумма платежа"] if x < 0)
            card_info["total_spent"] = round(sum(payment_sum), 2)

            # Суммируем кэшбэк, пропуская NaN
            cashback = [x for x in card_data["Кэшбэк"] if pd.notna(x)]
            card_info["cashback"] = sum(cashback)

            result.append(card_info)
    return result


def df_to_top_transactions(data: pd.DataFrame) -> list | list[dict]:
    """Функция принимает DataFrame, возвращает список словарей:
    [{"date": дата операции (str),
      "amount": Сумма операции (float),
      "category": Категория операции (str),
      "description": Описание операции (str)},
       ...]."""
    result = []
    top = data.sort_values("Сумма операции с округлением", ascending=False, inplace=False).head()
    for date, amount, category, description in zip(
        top["Дата платежа"], top["Сумма операции"], top["Категория"], top["Описание"]
    ):
        item = {"date": date, "amount": amount, "category": category, "description": description}
        result.append(item)
    return result


def cash_receipts(data: pd.DataFrame) -> dict:
    """Функция принимает DataFrame, возвращает словарь:
      {
        "total_amount": Сумма всех поступлений (int),
        "main": [
            {
              "category": Категория операции (str),
              "amount": Сумма операции (int)
            },
          ...
       }"""
    filtered_data = data[(data["Категория"] == "Переводы") & (data["Сумма платежа"] > 0)]
    total_amount = round(filtered_data["Сумма платежа"].sum())
    main = []
    # Заполняем список main.
    for _, row in filtered_data.iterrows():
        item = {"category": row["Категория"], "amount": round(row["Сумма операции"])}
        main.append(item)
    return {"total_amount": total_amount, "main": main}


def expenses_info(data: pd.DataFrame) -> dict:
    """Функция принимает DataFrame, возвращает словарь:
        {
            "total_amount": сумма операций (int),
            "main" Информация об оплатах (list):
            [
                {
                    "category": Категория операции (str),
                    "amount": сумма операции (int)
                }, ...
            ],
            "transfers_and_cash" Информация о переводах и снятии наличных (list):
            [
                {
                    "category": Категория операции (str),
                    "amount": сумма операции (int)
                }, ...
            ]
        }"""
    # Фильтруем операции по отрицательным значениям.
    expenses_data = data[data["Сумма платежа"] < 0].copy()

    # Определяем категории для переводов и снятия наличных.
    transfer_categories = {"Переводы", "Наличные"}

    # Разделяем данные на две группы с помощью filter
    transfers_data = list(
        filter(lambda row: row["Категория"] in transfer_categories, expenses_data.to_dict("records"))
    )
    main_expenses_data = list(
        filter(lambda row: row["Категория"] not in transfer_categories, expenses_data.to_dict("records"))
    )

    # Формируем списки словарей с помощью map
    main_list = list(
        map(
            lambda row: {"category": row["Категория"], "amount": int(row["Сумма операции с округлением"])},
            main_expenses_data,
        )
    )
    transfers_list = list(
        map(
            lambda row: {"category": row["Категория"], "amount": int(row["Сумма операции с округлением"])},
            transfers_data,
        )
    )

    # Общая сумма всех расходов.
    total_amount = round(expenses_data["Сумма операции с округлением"].sum())

    return {"total_amount": total_amount, "main": main_list, "transfers_and_cash": transfers_list}


def expenses_filter(data: DataFrame) -> DataFrame:
    """Функция принимает DataFrame и возвращает DataFrame, который содержит только операции с покупками."""
    categories_to_exclude = ["Переводы", "Услуги банка", "Наличные"]
    expenses_data = data[(data["Сумма платежа"] < 0) & ~data["Категория"].isin(categories_to_exclude)]

    return expenses_data


def transactions_for_investment_bank(path: str) -> list:
    """Функция принимает путь к файлу .xlsx и создает входные данные для аргумента "transactions"
    в функции "investment_bank". Возвращает список словарей."""
    data = read_excel(path)

    # Фильтруем DataFrame, оставляем только покупки.
    expenses_data = expenses_filter(data)

    # Преобразование даты в формат YYYY-MM-DD
    expenses_data["date"] = pd.to_datetime(expenses_data["Дата операции"], format="%d.%m.%Y %H:%M:%S").dt.strftime(
        "%Y-%m-%d"
    )

    # Копирование суммы в новую колонку
    expenses_data["amount"] = expenses_data["Сумма операции с округлением"]

    # Создание итогового списка словарей
    dict_data = expenses_data[["date", "amount"]].to_dict(orient="records")

    return dict_data


def df_to_json_transactions(df: pd.DataFrame) -> str:
    """
    Функция принимает DataFrame, возвращает JSON-ответ с транзакциями:
    [{
      "index": индекс транзакции в файле .xlsx (int),
      "date": {
        "operation": дата операции "DD.MM.YYYY HH:MM:SS" (str),
        "payment": дата платежа "28.08.2021" (str)
      },
      "cardNumber": Последние 4 цифры номера карты "*XXXX" (str),
      "state": Статус операции (str),
      "operationAmount": {
        "amount": Сумма операции (float),
        "currency": Валюта операции (str),
        "MCC": МСС-код (str)
      },
      "cashback": Кэшбэк (int),
      "category": Категория (str),
      "description": Описание (str),
      "bonus": Бонусы (включая кэшбэк) (float),
      "roundUpInvestment": Округление на инвесткопилку (float)
    },
    ...]
    """
    # Заменяем все NaN на "0".
    df = df.fillna(0)

    # Переименовываем колонки согласно входным данным.
    df.columns = [
        "operation",
        "payment",
        "cardNumber",
        "state",
        "amount",
        "currency",
        "paymentSumm",
        "paymentCurrency",
        "cashback",
        "category",
        "MCC",
        "description",
        "bonus",
        "roundUpInvestment",
        "roundedAmount",
    ]

    # Обрабатываем колонки с номерами карт и категории: заменяем значения "0" на "N_A".
    df[["cardNumber", "category"]] = df[["cardNumber", "category"]].replace(0, "N_A")

    # Создаём колонку id с индексами DataFrame (как номера строк в .xlsx).
    df["index"] = df.index + 2

    # Формируем вложенные структуры для date.
    df["date"] = df.apply(lambda row: {"operation": row["operation"], "payment": row["payment"]}, axis=1)

    # Формируем вложенные структуры для operationAmount.
    df["operationAmount"] = df.apply(
        lambda row: {
            "amount": float(row["amount"]) if row["amount"] != 0 else 0,
            "currency": str(row["currency"]) if row["currency"] != 0 else "N_A",
            "MCC": str(row["MCC"]) if row["MCC"] != 0 else "N_A",
        },
        axis=1,
    )

    # Выбираем итоговые колонки.
    result_df = df[
        [
            "index",
            "date",
            "cardNumber",
            "state",
            "operationAmount",
            "cashback",
            "category",
            "description",
            "bonus",
            "roundUpInvestment",
        ]
    ]

    # Конвертируем в JSON с нужной структурой
    return result_df.to_json(orient="records", force_ascii=False, indent=4)
