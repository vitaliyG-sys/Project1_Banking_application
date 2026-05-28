import os
from typing import Any, Callable, Optional

import pandas as pd

from src.processing import transactions_for_investment_bank
from src.reports import report_logger, spending_by_category, spending_by_weekday, spending_by_workday
from src.services import investment_bank, p2p_search, phone_number_search, simple_search, top_cashback_categories
from src.views import events, main_views


def logged_function(func: Callable, log_filename: Optional[str] = None) -> Callable:
    """
    Создаёт декорированную версию функции с указанным файлом логов.
     Принимает вызываемую функцию и опционально имя лог-файла.
     Возвращает декорированную функцию.
    """
    return report_logger(log_filename)(func)


def main() -> Any:
    """ Главная функция проекта принимает входные аргументы для всех функций,
        опционально со значением по умолчанию None.
        Возвращает результат выполнения выбранной функции."""

    # Путь к файлу с транзакциями по умолчанию.
    operations_path = os.path.join(os.path.dirname(__file__), "..", "data", "operations.xlsx")
    operations_data = pd.read_excel(operations_path)

    # Ввод имени лог файла.
    input_filename = (
        (input("Введите имя лог файла\n" "Если оставить пустым будет применено название вызываемой функции:")).replace(
            ".", "_"
        )
    ).lower()
    log_filename = input_filename + ".log" if input_filename else None

    while True:
        # Выбор функции.
        print(
            "1 - Главная\n"
            "2 - События\n"
            "3 - Выгодные категории повышенного кэшбека\n"
            "4 - Инвесткопилка\n"
            "5 - Простой поиск\n"
            "6 - Поиск по телефонным номерам\n"
            "7 - Поиск переводов физическим лицам\n"
            "8 - Траты по категории\n"
            "9 - Траты по дням недели\n"
            "10 - Траты в рабочий/выходной день\n"
            'Для выхода введите "0"\n'
        )
        function_number = input("Выберите номер функции :")

        if function_number == "0":
            return "завершение программы"

        try:
            # Подготовка к запуску функции "main_views".
            if function_number == "1":
                print(
                    'Выбрана функция "Главная".\n'
                    'Введите дату и время в формате "YYYY-MM-DD HH:MM:SS".\n'
                    '(Можно оставить пустым,тогда будет использована дата "2020-05-19 15:56:23") :'
                )
                date = input()
                if not date:
                    date = "2020-05-19 15:56:23"

                launch_logged_function = logged_function(main_views, log_filename=log_filename)
                args = (date,)

            # Подготовка к запуску функции "events".
            elif function_number == "2":

                print(
                    'Выбрана функция "События".\n'
                    'Введите дату в формате "DD.MM.YYYY".\n'
                    '(Можно оставить пустым,тогда будет использована дата "20.05.2019") :'
                )
                date = input()
                print(
                    "Введите ключевое значение.\n"
                    '"W" - неделя, на которую приходится дата.\n'
                    '"M" - месяц, на который приходится дата.\n'
                    '"Y" - год, на который приходится дата.\n'
                    '"ALL" - все данные до указанной даты.\n'
                    'При пустом значении функция применяет параметр по умолчанию "M".'
                )
                value = input()
                date = "20.05.2019" if not date else date

                launch_logged_function = logged_function(events, log_filename=log_filename)
                args = (date, value) if value else (date,)

            # Подготовка к запуску функции "top_cashback_categories".
            elif function_number == "3":
                print(
                    'Выбрана функция "Выгодные категории повышенного кэшбека".\n'
                    "Функция принимает в качестве аргумента данные с транзакциями (DataFrame).\n"
                    'В качестве тестовых данных применил "operations.xlsx".\n'
                )
                print('Введите год в формате "YYYY".\n' '(Можно оставить пустым,тогда будет использован год "2019") :')
                year = input()
                print('Введите месяц в формате "MM".\n' '(Можно оставить пустым,тогда будет использован месяц "05") :')
                month = input()

                data = operations_data
                year = year if year else "2019"
                month = month if month else "05"

                launch_logged_function = logged_function(top_cashback_categories, log_filename=log_filename)
                args = (data, year, month)

            # Подготовка к запуску функции "investment_bank".
            elif function_number == "4":
                print(
                    'Выбрана функция "Инвесткопилка".\n'
                    'Введите месяц в формате "YYY-MM".\n'
                    '(Можно оставить пустым,тогда будет использован месяц "2019-05") :'
                )
                month = input()
                print(
                    "Функция принимает в качестве аргумента данные с транзакциями (List[Dict]).\n"
                    'В качестве тестовых данных используется функция "transactions_for_investment_bank".\n'
                )
                print(
                    "Введите предел, до которого нужно округлять суммы операций (целое число 10/50/100).\n"
                    '(Можно оставить пустым,тогда предел будет "50") :'
                )
                limit = input()

                limit = int(limit) if limit else 50
                month = month if month else "2019-05"

                investment_transactions = transactions_for_investment_bank(operations_path)

                launch_logged_function = logged_function(investment_bank, log_filename=log_filename)
                args = (month, investment_transactions, limit)

            # Подготовка к запуску функции "simple_search".
            elif function_number == "5":
                print('Выбрана функция "Простой поиск".\n' "Введите слово для поиска.\n")
                key = input()

                launch_logged_function = logged_function(simple_search, log_filename=log_filename)
                args = (key,)

            # Подготовка к запуску функции "phone_number_search".
            elif function_number == "6":
                print('Выбрана функция "Поиск по телефонным номерам".\n')

                launch_logged_function = logged_function(phone_number_search, log_filename=log_filename)
                args = None

            # Подготовка к запуску функции "p2p_search"
            elif function_number == "7":
                print('Выбрана функция "Поиск переводов физическим лицам".\n')

                launch_logged_function = logged_function(p2p_search, log_filename=log_filename)
                args = None

            # Подготовка к запуску функции "spending_by_category".
            elif function_number == "8":
                print(
                    'Выбрана функция "Траты по категории".\n'
                    "Функция принимает в качестве аргумента данные с транзакциями (DataFrame).\n"
                    'В качестве тестовых данных применил "operations.xlsx".\n'
                )
                print(
                    "Введите название категории.\n"
                    "Например: Фастфуд/ Одежда и обувь/ Связь / Транспорт/ Различные товары.\n"
                    '(Можно оставить пустым,тогда категория будет "Супермаркеты") :'
                )
                category = input()
                print(
                    'Введите дату в формате "DD.MM.YYYY".\n'
                    "При пустом значении применяет текущую дату."
                    '(В качестве тестовых данных взамен текущей даты применил "20.05.2019".'
                    " т.к. текущая дата не принесет результатов.)"
                )
                date = input()

                transactions = operations_data
                category = category if category else "Супермаркеты"
                date = date if date else "20.05.2019"

                launch_logged_function = logged_function(spending_by_category, log_filename=log_filename)
                args = (transactions, category, date)

            # Подготовка к запуску функции "spending_by_weekday".
            elif function_number == "9":
                print(
                    'Выбрана функция "Траты по дням недели".\n'
                    "Функция принимает в качестве аргумента данные с транзакциями (DataFrame).\n"
                    'В качестве тестовых данных применил "operations.xlsx".\n'
                )

                print(
                    'Введите дату в формате "DD.MM.YYYY".\n'
                    "При пустом значении применяет текущую дату."
                    '(В качестве тестовых данных взамен текущей даты применил "20.05.2019".'
                    " т.к. текущая дата не принесет результатов.)"
                )
                date = input()

                transactions = operations_data
                date = date if date else "20.05.2019"

                launch_logged_function = logged_function(spending_by_weekday, log_filename=log_filename)
                args = (transactions, date)

            # Подготовка к запуску функции "spending_by_workday".
            elif function_number == "10":
                print(
                    'Выбрана функция "Траты в рабочий/выходной день".\n'
                    "Функция принимает в качестве аргумента данные с транзакциями (DataFrame).\n"
                    'В качестве тестовых данных применил "operations.xlsx".\n'
                )

                print(
                    'Введите дату в формате "DD.MM.YYYY".\n'
                    "При пустом значении применяет текущую дату."
                    '(В качестве тестовых данных взамен текущей даты применил "20.05.2019".'
                    " т.к. текущая дата не принесет результатов.)"
                )
                date = input()

                transactions = operations_data
                date = date if date else "20.05.2019"

                launch_logged_function = logged_function(spending_by_workday, log_filename=log_filename)
                args = (transactions, date)

            else:
                print("Выбран неправильный номер")
                continue

            result = launch_logged_function(*args) if args else launch_logged_function()
            return result
        except Exception as e:
            print(f"Ошибка при выполнении функции: {e}")

    return "Завершение программы"


if __name__ == "__main__":
    print(main())
