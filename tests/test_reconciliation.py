
"""Автоматические тесты расчётов и показателей складского аудита."""

import pandas as pd

from reconciliation import (
    calculate_audit_metrics,
    calculate_discrepancies,
    prepare_operations,
)


def test_prepare_operations():
    """Проверяет учёт направления движения складских операций."""
    operations = pd.DataFrame({
        "operation_type": ["receipt", "issue", "receipt", "issue"],
        "quantity": [100, 30, 50, 20],
    })

    result = prepare_operations(operations)
    actual = result["signed_quantity"].tolist()
    expect = [100, -30, 50, -20]

    assert actual == expect


def test_calculate_discrepancies():
    """Проверяет расчёт расхождений и классификацию остатков."""
    stock = pd.DataFrame({
        "expected_quantity": [100, 50, 80, 120],
        "actual_quantity": [90, 55, 80, 100],
    })

    result = calculate_discrepancies(stock)

    # Получение фактических результатов выполнения функции.
    actual_difference = result["difference"].tolist()
    actual_absolute_difference = result["absolute_difference"].tolist()
    actual_status = result["status"].tolist()
    actual_has_discrepancy = result["has_discrepancy"].tolist()

    # Ожидаемые результаты расчёта.
    expect_difference = [-10, 5, 0, -20]
    expect_absolute_difference = [10, 5, 0, 20]
    expect_status = ["shortage", "surplus", "match", "shortage"]
    expect_has_discrepancy = [True, True, False, True]

    assert actual_difference == expect_difference
    assert actual_absolute_difference == expect_absolute_difference
    assert actual_status == expect_status
    assert actual_has_discrepancy == expect_has_discrepancy


def test_audit_metrics_no_discrepancies():
    """Проверяет показатели аудита при полном совпадении остатков."""
    stock = pd.DataFrame({
        "expected_quantity": [100, 50, 80],
        "actual_quantity": [100, 50, 80],
    })

    result_discrepancies = calculate_discrepancies(stock)
    result = calculate_audit_metrics(result_discrepancies)

    assert result["total_positions"] == 3
    assert result["shortage_count"] == 0
    assert result["surplus_count"] == 0
    assert result["match_count"] == 3
    assert result["discrepancy_count"] == 0
    assert result["discrepancy_rate"] == 0
    assert result["total_shortage"] == 0
    assert result["total_surplus"] == 0
    assert result["total_absolute_difference"] == 0
    assert result["net_difference"] == 0


def test_audit_metrics_empty():
    """Проверяет расчёт показателей аудита при отсутствии данных."""
    stock = pd.DataFrame({
        "expected_quantity": [],
        "actual_quantity": [],
    })

    result_discrepancies = calculate_discrepancies(stock)

    assert result_discrepancies.empty

    result = calculate_audit_metrics(result_discrepancies)

    expect = {
        "total_positions": 0,
        "shortage_count": 0,
        "surplus_count": 0,
        "match_count": 0,
        "discrepancy_count": 0,
        "discrepancy_rate": 0,
        "total_shortage": 0,
        "total_surplus": 0,
        "total_absolute_difference": 0,
        "net_difference": 0,
    }

    assert result == expect
