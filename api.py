
"""REST API для доступа к аналитическим данным складского аудита."""

from fastapi import FastAPI

from database import load_dataframe
from schemas import AuditMetrics, CurrentStock, InventoryReconciliation


app = FastAPI()


@app.get("/health")
def health():
    """Проверяет доступность приложения без обращения к базе данных."""
    return {
        "status": "ok",
        "service": "Warehouse Audit",
    }


@app.get("/warehouses/{warehouse_id}/products/{product_id}")
def get_warehouse_product(warehouse_id: int, product_id: int):
    """
    Демонстрирует обработку параметров пути.

    Args:
        warehouse_id: Идентификатор склада.
        product_id: Идентификатор товара.

    Returns:
        dict: Переданные идентификаторы склада и товара.
    """
    return {
        "warehouse_id": warehouse_id,
        "product_id": product_id,
    }


@app.get("/stock", response_model=list[CurrentStock])
def get_stock(
    warehouse_id: int | None = None,
    product_id: int | None = None,
):
    """
    Возвращает текущие расчётные складские остатки.

    Args:
        warehouse_id: Необязательный идентификатор склада.
        product_id: Необязательный идентификатор товара.

    Returns:
        list: Складские остатки с учётом заданных фильтров.
    """
    query = """
        SELECT
            *
        FROM v_current_stock
        WHERE 1 = 1
    """

    params = []

    # Условия фильтрации добавляются только при наличии параметров.
    if warehouse_id is not None:
        query += " AND warehouse_id = %s"
        params.append(warehouse_id)

    if product_id is not None:
        query += " AND product_id = %s"
        params.append(product_id)

    # Значения параметров передаются отдельно от текста SQL-запроса.
    stock = load_dataframe(query, params)

    return stock.to_dict(orient="records")


@app.get("/reconciliation", response_model=list[InventoryReconciliation])
def get_reconciliation():
    """Возвращает детализированные результаты сверки инвентаризаций."""
    query = """
        SELECT
            *
        FROM v_inventory_reconciliation
    """

    reconciliation = load_dataframe(query)

    return reconciliation.to_dict(orient="records")


@app.get("/metrics", response_model=AuditMetrics)
def get_metrics():
    """Возвращает агрегированные показатели складского аудита."""
    query = """
        SELECT
            *
        FROM v_audit_metrics
    """

    metrics = load_dataframe(query)

    # Представление содержит одну строку со сводными показателями.
    return metrics.iloc[0].to_dict()
