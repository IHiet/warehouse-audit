from database import load_dataframe
from pathlib import Path
import json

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
    result = operations.copy()

    result["signed_quantity"] = result["quantity"]

    result.loc[
        result["operation_type"] == "issue",
        "signed_quantity"
    ] = -result["quantity"]

    return result


def calculate_expected_stock(operations):
    
    result = operations.groupby(
        ["product_id", "warehouse_id"],
        as_index=False
    ).agg(
        expected_quantity=("signed_quantity", "sum")
    )
    return result

""" expected_stock_df = calculate_expected_stock(prepared_operations_df)"""

def merge_inventory_operations(inventory, operations):
    result = inventory.merge(
        operations,
        on=["product_id", "warehouse_id"],
        how="left"
    )
    return result


def filter_operations_by_date(merged):
    result = merged.copy()
    result["valid_quantity"] = result["signed_quantity"].where(
        result["operation_date"] <= result["inventory_date"],
        other=0
    )
    return result


def calculate_stock_at_inventory(filtered):
    result = filtered.groupby(
        "inventory_id",
        as_index=False
    ).agg(
        product_id=("product_id", "first"),
        warehouse_id=("warehouse_id", "first"),
        inventory_date=("inventory_date", "first"),
        actual_quantity=("actual_quantity", "first"),
        expected_quantity=("valid_quantity", "sum")
    )
    return result


def calculate_discrepancies(stock):
    result = stock.copy()
    result["difference"] =  result["actual_quantity"] - result["expected_quantity"]
    result["absolute_difference"] = result["difference"].abs()
    result["status"] = "match"

    result.loc[
        result["difference"] < 0,
        "status"
    ] = "shortage"

    result.loc[
        result["difference"] > 0,
        "status"
    ] = "surplus"

    result["has_discrepancy"] = result["difference"] != 0

    return result


def calculate_audit_metrics(reconciliation):
    metrics = {
        "total_positions": len(reconciliation),
        "shortage_count": int((reconciliation["status"] == "shortage").sum()),
        "surplus_count": int((reconciliation["status"] == "surplus").sum()),
        "match_count": int((reconciliation["status"] == "match").sum()),
        "discrepancy_count": int(reconciliation["has_discrepancy"].sum()),
        "discrepancy_rate": float(round(reconciliation["has_discrepancy"].mean() * 100, 2) if len(reconciliation) > 0 else 0),
        "total_shortage": int(-reconciliation[reconciliation["status"] == "shortage"]["difference"].sum()),
        "total_surplus": int(reconciliation[reconciliation["status"] == "surplus"]["difference"].sum()),
        "total_absolute_difference": int(reconciliation["absolute_difference"].sum()),
        "net_difference": int(reconciliation["difference"].sum()) 
    }
    return metrics


def export_reconciliation(reconciliation):
    base_dir = Path(__file__).resolve().parent
    output_dir = base_dir / "reports"
    output_dir.mkdir(parents=True, exist_ok=True)
    file_path = output_dir / "reconciliation.csv"
    reconciliation.to_csv(
        file_path,
        index=False,
        sep=";",
        encoding="utf-8-sig"
    )
    return file_path


def export_audit_metrics(metrics):
    base_dir = Path(__file__).resolve().parent
    output_dir = base_dir / "reports"
    output_dir.mkdir(parents=True, exist_ok=True)
    file_path = output_dir / "audit_metrics.json"
    with open(file_path, "w", encoding="utf-8") as file:
        json.dump(
            metrics,
            file,
            ensure_ascii=False,
            indent=4
        )
    return file_path


def main():
    operations_df = load_dataframe(operations_query)
    inventory_df = load_dataframe(inventory_query)
    prepared_operations_df = prepare_operations(operations_df)
    merged_df = merge_inventory_operations(inventory_df, prepared_operations_df)
    filtered_df = filter_operations_by_date(merged_df)
    stock_at_inventory_df = calculate_stock_at_inventory(filtered_df)
    reconciliation_df = calculate_discrepancies(stock_at_inventory_df)
    audit_metrics = calculate_audit_metrics(reconciliation_df)
    report_path = export_reconciliation(reconciliation_df)
    metrics_path = export_audit_metrics(audit_metrics)

    print(f"Отчёт CSV сохранён: {report_path}")
    print(f"Отчёт JSON сохранён: {metrics_path}")

    print("\nРезультаты складского аудита:")

    for key, value in audit_metrics.items():
        print(f"{key}: {value}")

if __name__ == "__main__":
    main()