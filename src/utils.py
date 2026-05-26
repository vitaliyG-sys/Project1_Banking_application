import json
import os
import typing
from typing import Any

import pandas as pd
import requests
from dotenv import load_dotenv
from pandas import DataFrame


def read_excel(path: str | None = None) -> DataFrame:
    """Функция для считывания финансовых операций из Excel. Возвращает DataFrame."""
    try:
        if not path:
            path = os.path.join(os.path.dirname(__file__), "..", "data", "operations.xlsx")
        return pd.read_excel(path)
    except FileNotFoundError as e:
        print(e)
        return pd.DataFrame([])


def get_json_file(path: typing.Union[str, os.PathLike]) -> dict | Any:
    """Функция, которая принимает на вход путь до JSON-файла и десериализирует данные, возвращает объект Python.
    Если файл пустой или не найден, функция возвращает пустой словарь."""
    result: dict[str, str] = {}
    try:
        with open(path, "r", encoding="utf-8") as json_data:
            return json.load(json_data)
    except FileNotFoundError:
        print("Файл не найден")
        return result
    except json.JSONDecodeError:
        print("Ошибка декодирования файла")
        return result


def currency_conversion(currency_from: str, currency_to: str = "RUB") -> dict | Any:
    """Функция для обращения к внешнему API для получения текущего курса валют и конвертации суммы операции в рубли.
    Для конвертации валюты использован сервис "Exchange Rates Data API": https://apilayer.com/exchangerates_data-api.
    Параметры по умолчанию возвращают курс заданных единиц валют в рублях в формате json.
    """
    load_dotenv()
    API_KEY = os.getenv("CURRENCY_API_KEY")

    #    Пример запроса:
    # "https://api.apilayer.com/exchangerates_data/latest?symbols=USD,EUR,GBP,JPY&base=RUB"
    url = "https://api.apilayer.com/exchangerates_data/latest"
    headers = {"apikey": API_KEY}
    payload = {"symbols": currency_from, "base": currency_to}
    try:
        response = requests.get(url, headers=headers, params=payload, timeout=10)
        status_code = response.status_code
        result = response.json()
        if status_code == 200:
            return result
        else:
            raise Exception(f"Error {status_code}")
    except Exception as e:
        print(f"Ошибка получения данных 'currency' {e}")
        return {}

def stock_price_info(ticker: str) -> dict | Any:
    """Функция для обращения к внешнему API для получения текущей стоимости акции компании.
    Для конвертации валюты использован сервис "Quote Endpoint": https://www.alphavantage.co.
    Возвращает информацию об акциях в формате json.
    """
    load_dotenv()
    API_KEY = os.getenv("STOCK_API_KEY")
    #    Пример запроса:
    # 'https://www.alphavantage.co/query?function=GLOBAL_QUOTE&symbol=IBM&apikey=demo'

    url = "https://www.alphavantage.co/query"
    payload = {"function": "GLOBAL_QUOTE", "symbol": ticker, "apikey": API_KEY}
    try:
        response = requests.get(url, params=payload, timeout=5)
        status_code = response.status_code
        result = response.json()
        if status_code == 200:
            return result
        else:
            raise Exception(f"Error {status_code}")
    except Exception as e:
        print(f"Ошибка получения данных 'stock' {e}")
        return {}
