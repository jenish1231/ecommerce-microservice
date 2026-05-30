-- Seed inventory with sample product UUIDs
-- These correspond to product IDs that would be created by the product service.
-- Adjust product_id values to match actual products in your database.

INSERT INTO inventory.inventory (id, product_id, quantity_available, quantity_reserved)
VALUES
    (gen_random_uuid(), '00000001-0000-0000-0000-000000000001', 100, 0),
    (gen_random_uuid(), '00000001-0000-0000-0000-000000000002', 50,  0),
    (gen_random_uuid(), '00000001-0000-0000-0000-000000000003', 200, 0),
    (gen_random_uuid(), '00000001-0000-0000-0000-000000000004', 75,  0),
    (gen_random_uuid(), '00000001-0000-0000-0000-000000000005', 30,  0)
ON CONFLICT (product_id) DO NOTHING;
