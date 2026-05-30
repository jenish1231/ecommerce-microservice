-- Create inventory schema
CREATE SCHEMA IF NOT EXISTS inventory;

-- Inventory table
CREATE TABLE IF NOT EXISTS inventory.inventory (
    id                  UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    product_id          UUID NOT NULL UNIQUE,
    quantity_available  INT NOT NULL DEFAULT 0,
    quantity_reserved   INT NOT NULL DEFAULT 0
);

-- Indexes
CREATE INDEX IF NOT EXISTS idx_inventory_product_id ON inventory.inventory(product_id);
