
"""Сверка складских остатков и формирование аналитических отчётов."""

import json
from pathlib import Path

from database import load_dataframe


operations_query = """
    SELECT
        operation_id,
        product_id,
        warehouse_id,
        operation_type,
        quantity,
        operation_date
    FROM stock_operations
"""

inventory_query = """
    SELECT
        inventory_id,
        product_id,
        warehouse_id,
        actual_quantity,
        inventory_date
    FROM inventory
"""


def prepare_operations(operations):
    """
    Подготавливает складские операции для расчёта остатков.

    Args:
        operations: DataFrame со складскими операциями.

    Returns:
        pandas.DataFrame: Операции с учётом направления движения товара.
    """
    result = operations.copy()

    # Поступления увеличивают остаток, списания уменьшают.
    result["signed_quantity"] = result["quantity"]

    result.loc[
        result["operation_type"] == "issue",
        "signed_quantity",
    ] = -result["quantity"]

    return result


def calculate_expected_stock(operations):
    """
    Рассчитывает учётные остатки по товарам и складам.

    Args:
        operations: DataFrame с подготовленными складскими операциями.

    Returns:
        pandas.DataFrame: Расчётные остатки товаров по складам.
    """
    result = operations.groupby(
        ["product_id", "warehouse_id"],
        as_index=False,
    ).agg(
        expected_quantity=("signed_quantity", "sum"),
    )

    return result


def merge_inventory_operations(inventory, operations):
    """
    Объединяет результаты инвентаризаций со складскими операциями.

    Args:
        inventory: DataFrame с результатами инвентаризаций.
        operations: DataFrame с подготовленными складскими операциями.

    Returns:
        pandas.DataFrame: Объединённые данные инвентаризаций и операций.
    """
    # Левое соединение сохраняет все записи инвентаризаций,
    # в том числе позиции без складских операций.
    result = inventory.merge(
        operations,
        on=["product_id", "warehouse_id"],
        how="left",
    )

    return result


def filter_operations_by_date(merged):
    """
    Определяет операции, учитываемые при расчёте остатка.

    Args:
        merged: DataFrame с объединёнными инвентаризациями и операциями.

    Returns:
        pandas.DataFrame: Данные с количеством, учитываемым при расчёте.
    """
    result = merged.copy()

    # Операции после даты инвентаризации не влияют
    # на расчёт исторического остатка.
    result["valid_quantity"] = result["signed_quantity"].where(
        result["operation_date"] <= result["inventory_date"],
        other=0,
    )

    return result


def calculate_stock_at_inventory(filtered):
    """
    Рассчитывает учётные остатки на дату каждой инвентаризации.

    Args:
        filtered: DataFrame с подготовленными операциями и инвентаризациями.

    Returns:
        pandas.DataFrame: Фактические и расчётные остатки.
    """
    # Группировка по идентификатору инвентаризации позволяет
    # независимо рассчитывать остатки для каждой проверки.
    result = filtered.groupby(
        "inventory_id",
        as_index=False,
    ).agg(
        product_id=("product_id", "first"),
        warehouse_id=("warehouse_id", "first"),
        inventory_date=("inventory_date", "first"),
        actual_quantity=("actual_quantity", "first"),
        expected_quantity=("valid_quantity", "sum"),
    )

    return result


def calculate_discrepancies(stock):
    """
    Рассчитывает расхождения и классифицирует результаты инвентаризации.

    Args:
        stock: DataFrame с фактическими и расчётными остатками.

    Returns:
        pandas.DataFrame: Детализированные результаты сверки.
    """
    result = stock.copy()

    result["difference"] = (
        result["actual_quantity"] - result["expected_quantity"]
    )
    result["absolute_difference"] = result["difference"].abs()

    # По умолчанию остатки считаются совпадающими.
    result["status"] = "match"

    # Отрицательное расхождение соответствует недостаче.
    result.loc[
        result["difference"] < 0,
        "status",
    ] = "shortage"

    # Положительное расхождение соответствует излишку.
    result.loc[
        result["difference"] > 0,
        "status",
    ] = "surplus"

    result["has_discrepancy"] = result["difference"] != 0

    return result


def calculate_audit_metrics(reconciliation):
    """
    Рассчитывает агрегированные показатели складского аудита.

    Args:
        reconciliation: DataFrame с результатами сверки инвентаризаций.

    Returns:
        dict: Количественные и процентные показатели аудита.
    """
    metrics = {
        "total_positions": len(reconciliation),
        "shortage_count": int(
            (reconciliation["status"] == "shortage").sum()
        ),
        "surplus_count": int(
            (reconciliation["status"] == "surplus").sum()
        ),
        "match_count": int(
            (reconciliation["status"] == "match").sum()
        ),
        "discrepancy_count": int(
            reconciliation["has_discrepancy"].sum()
        ),
        "discrepancy_rate": float(
            round(reconciliation["has_discrepancy"].mean() * 100, 2)
            if len(reconciliation) > 0
            else 0
        ),
        "total_shortage": int(
            -reconciliation[
                reconciliation["status"] == "shortage"
            ]["difference"].sum()
        ),
        "total_surplus": int(
            reconciliation[
                reconciliation["status"] == "surplus"
            ]["difference"].sum()
        ),
        "total_absolute_difference": int(
            reconciliation["absolute_difference"].sum()
        ),
        "net_difference": int(
            reconciliation["difference"].sum()
        ),
    }

    return metrics


def export_reconciliation(reconciliation):
    """
    Сохраняет результаты сверки инвентаризаций в CSV-файл.

    Args:
        reconciliation: DataFrame с результатами сверки.

    Returns:
        pathlib.Path: Путь к сформированному CSV-отчёту.
    """
    base_dir = Path(__file__).resolve().parent
    output_dir = base_dir / "reports"
    output_dir.mkdir(parents=True, exist_ok=True)

    file_path = output_dir / "reconciliation.csv"

    # Кодировка UTF-8 с BOM используется для корректного
    # отображения кириллицы в Excel.
    reconciliation.to_csv(
        file_path,
        index=False,
        sep=";",
        encoding="utf-8-sig",
    )

    return file_path


def export_audit_metrics(metrics):
    """
    Сохраняет агрегированные показатели аудита в JSON-файл.

    Args:
        metrics: Словарь с показателями складского аудита.

    Returns:
        pathlib.Path: Путь к сформированному JSON-отчёту.
    """
    base_dir = Path(__file__).resolve().parent
    output_dir = base_dir / "reports"
    output_dir.mkdir(parents=True, exist_ok=True)

    file_path = output_dir / "audit_metrics.json"

    with open(file_path, "w", encoding="utf-8") as file:
        json.dump(
            metrics,
            file,
            ensure_ascii=False,
            indent=4,
        )

    return file_path


def main():
    """Запускает полный цикл складского аудита и формирует отчёты."""

    # Получение исходных данных из PostgreSQL.
    operations_df = load_dataframe(operations_query)
    inventory_df = load_dataframe(inventory_query)

    # Подготовка данных и расчёт остатков на даты инвентаризаций.
    prepared_operations_df = prepare_operations(operations_df)
    merged_df = merge_inventory_operations(
        inventory_df,
        prepared_operations_df,
    )
    filtered_df = filter_operations_by_date(merged_df)
    stock_at_inventory_df = calculate_stock_at_inventory(filtered_df)

    # Выявление расхождений и расчёт показателей аудита.
    reconciliation_df = calculate_discrepancies(stock_at_inventory_df)
    audit_metrics = calculate_audit_metrics(reconciliation_df)

    # Формирование аналитических отчётов.
    report_path = export_reconciliation(reconciliation_df)
    metrics_path = export_audit_metrics(audit_metrics)

    print(f"Отчёт CSV сохранён: {report_path}")
    print(f"Отчёт JSON сохранён: {metrics_path}")

    print("\nРезультаты складского аудита:")

    for key, value in audit_metrics.items():
        print(f"{key}: {value}")


if __name__ == "__main__":
    main()
