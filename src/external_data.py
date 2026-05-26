from src.utils import currency_conversion, stock_price_info


def request_currency(currencies: list) -> list | list[dict]:
    """Функция принимает список кодов валют,
    обращается к внешнему API через функцию "currency_conversion",
    возвращает список словарей:
    [{"currency": Код валюты (str),
      "rate": Курс валюты (float)},
      ...]."""
    currency_to_arg = ",".join(x for x in currencies)
    result = []
    requests_result = currency_conversion(currency_to_arg)

    for key, value in requests_result["rates"].items():
        converted_value = round(1 / value, 2)
        item = {"currency": key, "rate": converted_value}
        result.append(item)

    return result


def request_stocks(tickers: list) -> list | list[dict]:
    """Функция принимает список тикеров,
    обращается к внешнему API через функцию "stock_price_info",
    возвращает список словарей:
    [{"stock": Тикер (str),
      "price": Цена акции (float),
      ...]."""

    result = []
    for ticker in tickers:
        requests_result = stock_price_info(ticker)
        if requests_result:
            rrr = requests_result.get("Global Quote", {}).get("05. price")
            price = round(float(rrr), 2) if rrr else "Нет данных"
            item = {"stock": ticker, "price": price}
            result.append(item)
    return result
