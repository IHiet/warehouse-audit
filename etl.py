import requests
import pandas as pd
import psycopg
from database import get_connection

def extract_data(url):
    response = requests.get(url, timeout=10)

    response.raise_for_status()

    data = response.json()

    if not isinstance(data, list):
        raise ValueError("Ожидался список")

    return data

def transform_data(data):
    operations = pd.DataFrame(data)

    required_columns = {
        "external_id",
        "product_id",
        "warehouse_id",
        "operation_type",
        "quantity",
        "operation_date"
    }

    missing_columns = required_columns - set(operations.columns)

    if missing_columns:
        raise ValueError ("Отсутствуют обязательные столбцы:", missing_columns)

    if operations[list(required_columns)].isna().any().any():
        raise ValueError("Ошибка: пропущенные значения")

    operations["product_id"] = pd.to_numeric(
        operations["product_id"],
        errors="raise"
    )

    operations["warehouse_id"] = pd.to_numeric(
            operations["warehouse_id"],
            errors="raise"
        )

    operations["quantity"] = pd.to_numeric(
            operations["quantity"],
            errors="raise"
        )

    operations["operation_date"] = pd.to_datetime(
                operations["operation_date"],
                errors="raise",
                utc=True
            )

    if ((operations["product_id"] <= 0) | (operations["product_id"] % 1 != 0)).any():
        raise ValueError("Id товара должен быть целым положительным числом")

    if ((operations["warehouse_id"] <= 0) | (operations["warehouse_id"] % 1 != 0)).any():
            raise ValueError("Id склада должен быть целым положительным числом")

    if ((operations["quantity"] <= 0) | (operations["quantity"] % 1 != 0)).any():
            raise ValueError("Количество товара должно быть целым положительным числом")

    if (~operations["operation_type"].isin(["receipt", "issue"])).any():
         raise ValueError("недопустимый статус операции")

    operations["external_id"] = operations["external_id"].astype(str).str.strip()

    if (operations["external_id"] == "").any():
         raise ValueError("Id не может быть пустым")

    operations["product_id"] = operations["product_id"].astype("int64")
    operations["warehouse_id"] = operations["warehouse_id"].astype("int64")
    operations["quantity"] = operations["quantity"].astype("int64")

    operations = operations.drop_duplicates()

    if operations.duplicated(subset=["external_id"]).any():
         raise ValueError("Обнаружены повторяющиеся id")

    return operations

def load_data(operations):
    query = """
        INSERT INTO stock_operations (
            external_id,
            product_id,
            warehouse_id,
            operation_type,
            quantity,
            operation_date
        )
        VALUES (%s, %s, %s, %s, %s, %s)
        ON CONFLICT (external_id) DO NOTHING
    """

    columns = [
         "external_id",
         "product_id",
         "warehouse_id",
         "operation_type",
         "quantity",
         "operation_date"
    ]

    rows = list(
         operations[columns].itertuples(index=False, name=None)
    )

    with get_connection() as connection:
         with connection.cursor() as cursor:
            cursor.executemany(query, rows)

            inserted_count = cursor.rowcount

    return inserted_count

def main():
   
    try:
        url = "http://127.0.0.1:8000/operations.json"
        result_extraction = extract_data(url) 
        result_transform = transform_data(result_extraction)
        result_load = load_data(result_transform)

        received_count = len(result_extraction)
        transformed_count = len(result_transform)
        duplicates_count = received_count - transformed_count
        inserted_count = result_load
        skipped_count = transformed_count - inserted_count

        print("Количество полученных записей:", received_count)
        print("Количество записей после Transform:", transformed_count)
        print("Количество удалённых дубликатов:", duplicates_count)
        print("Количество добавленных записей:", inserted_count)
        print("Количество пропущенных при загрузке записей:", skipped_count)

    except requests.exceptions.RequestException as error:
        print("Ошибка получения данных:", error)

    except ValueError as error:
        print("Ошибка качества данных:", error)

    except psycopg.Error as error:
        print("Ошибка базы данных:", error)

if __name__ == "__main__":
     main()
    

