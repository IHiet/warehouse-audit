
-- Project: Warehouse Audit
-- File: 05_create_views.sql
-- Database: PostgreSQL
-- Назначение: создание аналитических представлений для расчёта
-- складских остатков, сверки инвентаризаций и формирования
-- сводных показателей складского аудита.
-- Выполнять после создания исходных таблиц.
-- Допускается повторное выполнение при совместимой структуре
-- существующих представлений.

-- Представление текущих расчётных складских остатков
-- Одна строка соответствует одному товару на конкретном складе.
-- Учитываются все зарегистрированные складские операции.
CREATE OR REPLACE VIEW v_current_stock as
WITH divided_stock_operations as (
    SELECT 
        product_id,
        warehouse_id,
        SUM(CASE WHEN operation_type = 'receipt' THEN quantity ELSE 0 END) AS total_receipts,
        SUM(CASE WHEN operation_type = 'issue' THEN quantity ELSE 0 END) AS total_issues,
        COUNT(*) AS operations_count
    FROM stock_operations
    GROUP BY product_id, warehouse_id
)
SELECT
    product_id,
    warehouse_id,
    total_receipts,
    total_issues,
    total_receipts - total_issues AS expected_quantity,
    operations_count
FROM divided_stock_operations;

-- Представление исторических остатков и расхождений
-- Одна строка соответствует отдельной инвентаризационной позиции.
-- Учитываются только операции, совершённые не позднее даты соответствующей инвентаризации.
CREATE OR REPLACE VIEW v_inventory_reconciliation AS
WITH inventory_indicators AS (
    SELECT
        i.inventory_id,
        i.product_id,
        i.warehouse_id,
        i.inventory_date,
        i.actual_quantity,
        SUM(CASE WHEN s.operation_type = 'receipt' THEN quantity ELSE 0 END) 
            - SUM(CASE WHEN s.operation_type = 'issue' THEN quantity ELSE 0 END)
            as expected_quantity
    FROM inventory AS i
    LEFT JOIN stock_operations AS s
        ON i.product_id = s.product_id
        AND i.warehouse_id = s.warehouse_id
        AND s.operation_date <= i.inventory_date
    GROUP BY i.inventory_id, i.product_id, i.warehouse_id, i.inventory_date, i.actual_quantity
), inventory_difference_indicators AS (
    SELECT
        inventory_id,
        product_id,
        warehouse_id,
        inventory_date,
        actual_quantity,
        expected_quantity, 
        actual_quantity - expected_quantity AS difference,
        ABS(actual_quantity - expected_quantity) AS absolute_difference
    FROM inventory_indicators
)
SELECT
    inventory_id,
    product_id,
    warehouse_id,
    inventory_date,
    actual_quantity,
    expected_quantity, 
    difference,
    absolute_difference,
    CASE
        WHEN difference < 0 THEN 'shortage'
        WHEN difference > 0 THEN 'surplus'
        ELSE 'match'
    END AS status,
    difference != 0 AS has_discrepancy
FROM inventory_difference_indicators;

-- Представление сводных показателей складского аудита
-- Возвращает одну строку с десятью аналитическими показателями.
-- При отсутствии инвентаризаций показатели равны нулю.
CREATE OR REPLACE VIEW v_audit_metrics AS
WITH audit_indicators AS (
    SELECT
        COUNT(*) AS total_positions,
        COUNT(*) FILTER (
            WHERE status ='shortage'
        ) AS shortage_count,
        COUNT(*) FILTER (
            WHERE status ='surplus'
        ) AS surplus_count,
        COUNT(*) FILTER (
            WHERE status ='match'
        ) AS match_count,
        COUNT(*) FILTER (
            WHERE status !='match'
        ) AS discrepancy_count,
        COALESCE (SUM(absolute_difference) FILTER (
            WHERE status ='shortage'
        ),0) AS total_shortage,
        COALESCE (SUM(absolute_difference) FILTER (
            WHERE status ='surplus'
        ),0) AS total_surplus,
        COALESCE (SUM(absolute_difference), 0) AS total_absolute_difference,
        COALESCE (SUM(difference), 0) AS net_difference
    FROM v_inventory_reconciliation
)
SELECT
    total_positions,
    shortage_count,
    surplus_count,
    match_count,
    discrepancy_count,
    ROUND( COALESCE(discrepancy_count * 100.0 / NULLIF(total_positions, 0), 0), 2) AS discrepancy_rate,
    total_shortage,
    total_surplus,
    total_absolute_difference,
    net_difference
FROM audit_indicators;