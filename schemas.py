
"""Модели данных для аналитических ответов REST API."""

from datetime import datetime
from typing import Literal

from pydantic import BaseModel


class CurrentStock(BaseModel):
    """Модель текущих расчётных остатков товаров по складам."""

    product_id: int
    warehouse_id: int
    total_receipts: int
    total_issues: int
    expected_quantity: int
    operations_count: int


class InventoryReconciliation(BaseModel):
    """Модель результатов сверки фактических и расчётных остатков."""

    inventory_id: int
    product_id: int
    warehouse_id: int
    inventory_date: datetime
    actual_quantity: int
    expected_quantity: int
    difference: int
    absolute_difference: int
    status: Literal["shortage", "surplus", "match"]
    has_discrepancy: bool


class AuditMetrics(BaseModel):
    """Модель агрегированных показателей складского аудита."""

    total_positions: int
    shortage_count: int
    surplus_count: int
    match_count: int
    discrepancy_count: int

    # Доля позиций с расхождениями в процентах.
    discrepancy_rate: float

    total_shortage: int
    total_surplus: int
    total_absolute_difference: int
    net_difference: int
