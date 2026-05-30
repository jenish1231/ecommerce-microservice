#!/bin/sh
# Initializes all PostgreSQL schemas for the ecomm project.
# Runs once after postgres is healthy; safe to re-run (uses IF NOT EXISTS).
set -e

PSQL="psql -h ${PGHOST:-ecom-db} -U ${PGUSER:-postgres} -d ${PGDATABASE:-ecom-db}"

echo "==> Creating schemas..."
$PSQL -c "
  CREATE SCHEMA IF NOT EXISTS products;
  CREATE SCHEMA IF NOT EXISTS users;
  CREATE SCHEMA IF NOT EXISTS orders;
  CREATE SCHEMA IF NOT EXISTS inventory;
"

echo "==> Setting up product-service tables..."
# Prepend search_path so table.sql (which has no schema prefix) lands in 'products'
{
  echo "SET search_path TO products;"
  cat /sql/product-tables.sql
} | $PSQL || echo "product tables already exist, skipping"

echo "==> Seeding product data..."
$PSQL -f /sql/product-seed.sql || echo "product seed already applied, skipping"

echo "==> Setting up user-service tables..."
# user-service table.sql already has SET SEARCH_PATH="users", just need the schema to exist
$PSQL -f /sql/user-tables.sql || echo "user tables already exist, skipping"

echo "==> Setting up order-service tables..."
$PSQL -f /sql/order-tables.sql

echo "==> Setting up inventory-service tables..."
$PSQL -f /sql/inventory-tables.sql

echo "==> Seeding inventory data..."
$PSQL -f /sql/inventory-seed.sql || echo "inventory seed already applied, skipping"

echo "==> DB initialization complete!"
