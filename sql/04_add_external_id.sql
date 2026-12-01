-- Project: Warehouse Audit
-- File: 04_add_external_id.sql
-- Database: PostgreSQL
-- Назначение: добавление внешнего идентификатора складских
-- операций для предотвращения повторной загрузки данных при ETL.
-- Выполнять после 01_create_tables.sql.
-- Повторное выполнение не предусмотрено.

-- Добавление внешнего идентификатора складской операции
ALTER TABLE stock_operations
ADD external_id VARCHAR(50) NULL;

-- Добавление ограничения уникальности внешнего идентификатора
ALTER TABLE stock_operations
ADD CONSTRAINT uq_stock_operations_external_id UNIQUE (external_id);