
"""Автоматические тесты преобразования и валидации данных ETL."""

import pytest

from etl import transform_data


@pytest.mark.parametrize("quantity", [-50, 0, 2.5, "abc"])
def test_transform_data_invalid_quantity(quantity):
    """Проверяет отклонение операций с некорректным количеством товара."""
    data = [
        {
            "external_id": "TEST-001",
            "product_id": 1,
            "warehouse_id": 1,
            "operation_type": "receipt",
            "quantity": quantity,
            "operation_date": "2026-11-26T10:00:00+03:00",
        }
    ]

    # Некорректные данные должны приводить к исключению ValueError.
    with pytest.raises(ValueError):
        transform_data(data)


def test_transform_data_valid():
    """Проверяет преобразование корректных складских операций."""
    data = [
        {
            "external_id": "  TEST-002  ",
            "product_id": "1",
            "warehouse_id": "2",
            "operation_type": "receipt",
            "quantity": "50",
            "operation_date": "2026-11-26T10:00:00+03:00",
        }
    ]

    result = transform_data(data)

    result_rows = len(result)
    result_external_id = result["external_id"].iloc[0]
    result_product_id = result["product_id"].iloc[0]
    result_warehouse_id = result["warehouse_id"].iloc[0]
    result_quantity = result["quantity"].iloc[0]
    result_operation_type = result["operation_type"].iloc[0]

    # Проверка количества записей и результатов преобразования.
    assert result_rows == 1
    assert result_external_id == "TEST-002"
    assert result_product_id == 1
    assert result_warehouse_id == 2
    assert result_quantity == 50
    assert result_operation_type == "receipt"
