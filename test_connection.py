
"""Проверка подключения к PostgreSQL и выполнения SQL-запросов."""

import psycopg

from database import load_dataframe


operations_query = """
    SELECT *
    FROM stock_operations
    ORDER BY operation_id
"""

products_query = """
    SELECT *
    FROM products
    ORDER BY product_id
"""

category_query = """
    SELECT *
    FROM products
    WHERE category_id = %s
        AND is_active = TRUE
    ORDER BY product_id
"""


def main():
    """Проверяет подключение к базе данных и получение результатов запросов."""
    try:
        # Проверка №1. Получение складских операций.
        operations_df = load_dataframe(operations_query)

        print("\nСкладские операции:")
        print(operations_df.head())
        print("Количество записей:", len(operations_df))

        # Проверка №2. Получение справочника товаров.
        products_df = load_dataframe(products_query)

        print("\nВсе товары:")
        print(products_df.head())
        print("Количество записей:", len(products_df))

        # Проверка №3. Выполнение параметризованного SQL-запроса.
        category_df = load_dataframe(category_query, (2,))

        print("\nАктивные товары категории №2:")
        print(category_df.head())
        print("Количество записей:", len(category_df))

    except psycopg.OperationalError as error:
        print("Ошибка подключения:", error)

    except psycopg.ProgrammingError as error:
        print("Ошибка SQL-запроса:", error)

    except psycopg.Error as error:
        print("Другая ошибка PostgreSQL:", error)


if __name__ == "__main__":
    main()
