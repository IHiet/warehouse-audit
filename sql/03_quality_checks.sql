-- Project: Warehouse Audit
-- File: 03_quality_checks.sql
-- Database: PostgreSQL
-- Назначение: проверка качества и целостности складских данных.
-- Выполнять после 01_create_tables.sql и 02_insert_sample_data.sql.
-- Скрипт не изменяет данные в таблицах.

-- Проверка количества записей рассчитана на исходный тестовый набор.
-- Расчёт накопленных остатков предполагает нулевые начальные остатки
-- и полную историю складских операций.

-- Проверка количества записей в таблицах
SELECT 
	'categories' AS table_name,
	COUNT(*) AS row_count
FROM categories

UNION ALL

SELECT 
	'products',
	COUNT(*)
FROM products

UNION ALL 

SELECT 
	'warehouses',
	COUNT(*)
FROM warehouses

UNION ALL 

SELECT 
	'stock_operations',
	COUNT(*)
FROM stock_operations

UNION ALL

SELECT 
	'inventory',
	COUNT(*)
FROM inventory;

-- Проверка соответствия количества записей ожидаемым значениям
WITH warehouse_check AS (
	SELECT 
		'categories' AS table_name,
		COUNT(*) AS actual_count,
		5 AS expected_count
	FROM categories

	UNION ALL

	SELECT 
		'products',
		COUNT(*),
		10
	FROM products

	UNION ALL

	SELECT 
		'warehouses',
		COUNT(*),
		3
	FROM warehouses

	UNION ALL

	SELECT 
		'stock_operations',
		COUNT(*),
		15
	FROM stock_operations

	UNION ALL

	SELECT
		'inventory',
		COUNT(*),
		7
	FROM inventory
)
SELECT
	table_name,
	actual_count,
	expected_count,
	actual_count - expected_count AS difference,
	CASE 
		WHEN actual_count = expected_count THEN 'PASS'
		ELSE 'FAIL'
	END AS check_status
FROM warehouse_check;

-- Выявление потенциальных дубликатов складских операций
SELECT 
	product_id, 
	warehouse_id,
	operation_type,
	quantity,
	operation_date,
	count(*) AS duplicate_count
FROM stock_operations
GROUP BY 
	product_id, 
	warehouse_id,
	operation_type,
	quantity,
	operation_date
HAVING count(*) > 1;

-- Выявление операций, зарегистрированных раньше даты их совершения
SELECT 
	operation_id,
	product_id,
	warehouse_id,
	operation_date,
	created_at,
	created_at - operation_date AS registration_delay
FROM stock_operations 
WHERE created_at < operation_date;

-- Выявление складских операций с отсутствующими товарами или складами
WITH operation_status AS (
	SELECT
		s.operation_id,
		s.product_id,
		s.warehouse_id,
		CASE 
			WHEN p.product_id IS NULL THEN 'FAIL'
			ELSE 'PASS'
		END AS product_status,
		CASE 
			WHEN w.warehouse_id IS NULL THEN 'FAIL'
			ELSE 'PASS'
		END AS warehouse_status
	FROM stock_operations AS s
	LEFT JOIN products AS p 
		ON s.product_id = p.product_id
	LEFT JOIN warehouses AS w
		ON s.warehouse_id = w.warehouse_id
)
SELECT 
	operation_id,
	product_id,
	warehouse_id,
	product_status,
	warehouse_status
FROM operation_status	
WHERE product_status = 'FAIL' OR warehouse_status = 'FAIL';

-- Выявление отрицательных накопленных остатков по товарам и складам
WITH stock_details AS (
	SELECT 
		operation_id,
		product_id,
		warehouse_id,
		operation_date,
		operation_type,
		quantity,
		SUM(
			CASE 
				WHEN operation_type = 'receipt' THEN quantity
				WHEN operation_type = 'issue' THEN -quantity
			END
		) OVER (
			PARTITION BY product_id, warehouse_id
			ORDER BY operation_date, operation_id
			ROWS BETWEEN UNBOUNDED PRECEDING AND CURRENT ROW
		) AS running_balance
	FROM stock_operations
)
SELECT 
	*
FROM stock_details
WHERE running_balance < 0;