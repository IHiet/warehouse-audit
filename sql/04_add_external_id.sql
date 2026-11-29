-- Добавление нового столбца, которая допускает значения NULL
ALTER TABLE stock_operations
ADD external_id VARCHAR(50) NULL;

-- Добавление ограничения уникальности для нового столбца
ALTER TABLE stock_operations
ADD CONSTRAINT uq_stock_operations_external_id UNIQUE (external_id);