
"""Подключение к PostgreSQL и загрузка данных в pandas DataFrame."""

import os

import pandas as pd
import psycopg
from dotenv import load_dotenv


def get_connection():
    """Создаёт и возвращает подключение к PostgreSQL."""

    load_dotenv()

    # Получение параметров подключения из переменных окружения.
    host = os.getenv("DB_HOST")
    port = os.getenv("DB_PORT")
    dbname = os.getenv("DB_NAME")
    user = os.getenv("DB_USER")
    password = os.getenv("DB_PASSWORD")

    connection = psycopg.connect(
        host=host,
        port=port,
        dbname=dbname,
        user=user,
        password=password,
        connect_timeout=5,
    )

    return connection


def load_dataframe(query, params=None):
    """
    Выполняет SQL-запрос и возвращает результат в виде DataFrame.

    Args:
        query: Текст SQL-запроса.
        params: Необязательные параметры SQL-запроса.

    Returns:
        pandas.DataFrame: Результат выполнения SQL-запроса.
    """

    with get_connection() as connection:
        with connection.cursor() as cursor:
            cursor.execute(query, params)

            rows = cursor.fetchall()

            # Получение названий столбцов из метаданных результата.
            columns = [
                column.name
                for column in cursor.description
            ]

            df = pd.DataFrame(rows, columns=columns)

    return df
