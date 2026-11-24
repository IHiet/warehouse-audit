import psycopg
import pandas as pd
import os
from dotenv import load_dotenv

def get_connection():
    load_dotenv()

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
        connect_timeout=5
    ) 

    return connection

def load_dataframe(query, params=None):
    with get_connection() as connection:

        with connection.cursor() as cursor:
            cursor.execute(query, params)

            rows = cursor.fetchall()

            columns = [
                column.name
                for column in cursor.description
            ]

            
            df = pd.DataFrame(rows, columns=columns)

    return df
