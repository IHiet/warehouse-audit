import pandas as pd

from reconciliation import (
    prepare_operations,
    merge_inventory_operations,
    filter_operations_by_date,
    calculate_stock_at_inventory,
    calculate_discrepancies,
    calculate_audit_metrics
)

operations = pd.DataFrame({
    "operation_id": [1, 2, 3],
    "product_id": [1, 1, 1],
    "warehouse_id": [1, 1, 1],
    "operation_type": ["receipt", "issue", "receipt"],
    "quantity": [100, 30, 50],
    "operation_date": pd.to_datetime([
        "2026-11-10",
        "2026-11-12",
        "2026-11-18"
    ])
})

inventory = pd.DataFrame({
    "inventory_id": [1, 2, 3],
    "product_id": [1, 1, 2],
    "warehouse_id": [1, 1, 1],
    "actual_quantity": [65, 120, 10],
    "inventory_date": pd.to_datetime([
        "2026-11-15",
        "2026-11-20",
        "2026-11-20"
    ])
})

prepared = prepare_operations(operations)
merged = merge_inventory_operations(inventory, prepared)
filtered = filter_operations_by_date(merged)
stock = calculate_stock_at_inventory(filtered)
result = calculate_discrepancies(stock)
metrics = calculate_audit_metrics(result)

print(result.to_string(index=False))

for key, value in metrics.items():
    print(f"{key}: {value}")

assert len(result) == 3
assert result["expected_quantity"].tolist() == [70, 120, 0]
assert result["difference"].tolist() == [-5, 0, 10]
assert result["status"].tolist() == ["shortage", "match", "surplus"]

assert metrics["total_shortage"] == 5
assert metrics["total_surplus"] == 10
assert metrics["total_absolute_difference"] == 15
assert metrics["net_difference"] == 5

print("Все проверки успешно пройдены")