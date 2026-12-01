from fastapi import FastAPI
from database import load_dataframe
from schemas import CurrentStock, InventoryReconciliation, AuditMetrics

app = FastAPI()

@app.get("/health")
def health():
    print("Функция health вызвана!")

    return {
        "status": "ok",
        "service": "Warehouse Audit"    
    }

@app.get("/warehouses/{warehouse_id}/products/{product_id}")
def get_warehouse_product(warehouse_id: int, product_id: int):
    return {
        "warehouse_id": warehouse_id,
        "product_id": product_id
    }

@app.get("/stock", response_model=list[CurrentStock])
def get_stock(warehouse_id: int | None = None, product_id: int | None = None):
    query = """
        SELECT
            *
        FROM v_current_stock
        WHERE 1 = 1
    """

    params = []

    if warehouse_id is not None:
        query += "AND warehouse_id = %s"
        params.append(warehouse_id)

    if product_id is not None:
        query += " AND product_id = %s"
        params.append(product_id)

    stock = load_dataframe(query, params)
    
    return stock.to_dict(orient="records")

@app.get("/reconciliation", response_model=list[InventoryReconciliation])
def get_reconciliation():
    query = """
        SELECT
            *
        FROM v_inventory_reconciliation
    """

    reconciliation = load_dataframe(query)
    
    return reconciliation.to_dict(orient="records")

@app.get("/metrics", response_model=AuditMetrics)
def get_metrics():
    query = """
        SELECT
            *
        FROM v_audit_metrics
    """

    metrics = load_dataframe(query)
    
    return metrics.iloc[0].to_dict()