-- =============================================================
-- PRODUCT SERVICE — PostgreSQL Schema
-- Database: product_db
-- (Elasticsearch index definitions appended at the bottom as comments)
-- =============================================================

CREATE EXTENSION IF NOT EXISTS "pgcrypto";
CREATE EXTENSION IF NOT EXISTS "ltree";    -- hierarchical categories

-- -------------------------------------------------------------
-- ENUM types
-- -------------------------------------------------------------
CREATE TYPE product_status  AS ENUM ('draft', 'active', 'archived', 'deleted');
CREATE TYPE variant_status  AS ENUM ('active', 'inactive', 'discontinued');

-- -------------------------------------------------------------
-- categories  (tree structure via ltree)
-- -------------------------------------------------------------
CREATE TABLE categories (
    id          UUID        PRIMARY KEY DEFAULT gen_random_uuid(),
    slug        VARCHAR(100) NOT NULL UNIQUE,
    name        VARCHAR(200) NOT NULL,
    description TEXT,
    path        LTREE       NOT NULL,            -- e.g. 'electronics.phones.smartphones'
    image_url   TEXT,
    is_active   BOOLEAN     NOT NULL DEFAULT TRUE,
    sort_order  INT         NOT NULL DEFAULT 0,
    created_at  TIMESTAMPTZ NOT NULL DEFAULT NOW(),
    updated_at  TIMESTAMPTZ NOT NULL DEFAULT NOW()
);

CREATE INDEX idx_categories_path     ON categories USING GIST (path);
CREATE INDEX idx_categories_slug     ON categories (slug);
CREATE INDEX idx_categories_active   ON categories (is_active) WHERE is_active = TRUE;

-- -------------------------------------------------------------
-- brands
-- -------------------------------------------------------------
CREATE TABLE brands (
    id          UUID         PRIMARY KEY DEFAULT gen_random_uuid(),
    slug        VARCHAR(100) NOT NULL UNIQUE,
    name        VARCHAR(200) NOT NULL,
    logo_url    TEXT,
    created_at  TIMESTAMPTZ  NOT NULL DEFAULT NOW()
);

-- -------------------------------------------------------------
-- products
-- -------------------------------------------------------------
CREATE TABLE products (
    id              UUID           PRIMARY KEY DEFAULT gen_random_uuid(),
    sku_prefix      VARCHAR(50)    NOT NULL UNIQUE,   -- e.g. "SHOE-NK-AIR"
    name            VARCHAR(500)   NOT NULL,
    slug            VARCHAR(500)   NOT NULL UNIQUE,
    description     TEXT,
    short_desc      VARCHAR(500),
    category_id     UUID           NOT NULL REFERENCES categories (id),
    brand_id        UUID           REFERENCES brands (id),
    status          product_status NOT NULL DEFAULT 'draft',
    tags            TEXT[]         NOT NULL DEFAULT '{}',
    attributes      JSONB          NOT NULL DEFAULT '{}',  -- flexible: {"material":"leather","gender":"unisex"}
    rating_avg      NUMERIC(3,2)   NOT NULL DEFAULT 0.00,
    rating_count    INT            NOT NULL DEFAULT 0,
    is_digital      BOOLEAN        NOT NULL DEFAULT FALSE,
    requires_shipping BOOLEAN      NOT NULL DEFAULT TRUE,
    created_at      TIMESTAMPTZ    NOT NULL DEFAULT NOW(),
    updated_at      TIMESTAMPTZ    NOT NULL DEFAULT NOW(),
    deleted_at      TIMESTAMPTZ
);

CREATE INDEX idx_products_category_id ON products (category_id);
CREATE INDEX idx_products_brand_id    ON products (brand_id);
CREATE INDEX idx_products_status      ON products (status);
CREATE INDEX idx_products_slug        ON products (slug);
CREATE INDEX idx_products_tags        ON products USING GIN (tags);
CREATE INDEX idx_products_attributes  ON products USING GIN (attributes);
CREATE INDEX idx_products_deleted_at  ON products (deleted_at) WHERE deleted_at IS NOT NULL;

-- -------------------------------------------------------------
-- product_variants  (each variant = a purchasable SKU)
-- -------------------------------------------------------------
CREATE TABLE product_variants (
    id              UUID           PRIMARY KEY DEFAULT gen_random_uuid(),
    product_id      UUID           NOT NULL REFERENCES products (id) ON DELETE CASCADE,
    sku             VARCHAR(100)   NOT NULL UNIQUE,   -- globally unique SKU
    name            VARCHAR(200)   NOT NULL,          -- e.g. "Red / XL"
    price           NUMERIC(12,2)  NOT NULL CHECK (price >= 0),
    compare_price   NUMERIC(12,2)  CHECK (compare_price >= 0),   -- strike-through price
    currency        CHAR(3)        NOT NULL DEFAULT 'USD',
    weight_grams    INT,
    dimensions      JSONB,          -- {"length_mm":300,"width_mm":200,"height_mm":50}
    options         JSONB          NOT NULL DEFAULT '{}',  -- {"color":"Red","size":"XL"}
    barcode         VARCHAR(100),
    status          variant_status NOT NULL DEFAULT 'active',
    sort_order      INT            NOT NULL DEFAULT 0,
    created_at      TIMESTAMPTZ    NOT NULL DEFAULT NOW(),
    updated_at      TIMESTAMPTZ    NOT NULL DEFAULT NOW()
);

CREATE INDEX idx_variants_product_id ON product_variants (product_id);
CREATE INDEX idx_variants_sku        ON product_variants (sku);
CREATE INDEX idx_variants_status     ON product_variants (status);
CREATE INDEX idx_variants_options    ON product_variants USING GIN (options);

-- -------------------------------------------------------------
-- product_images
-- -------------------------------------------------------------
CREATE TABLE product_images (
    id          UUID        PRIMARY KEY DEFAULT gen_random_uuid(),
    product_id  UUID        NOT NULL REFERENCES products (id) ON DELETE CASCADE,
    variant_id  UUID        REFERENCES product_variants (id) ON DELETE SET NULL,
    url         TEXT        NOT NULL,
    alt_text    VARCHAR(300),
    sort_order  INT         NOT NULL DEFAULT 0,
    is_primary  BOOLEAN     NOT NULL DEFAULT FALSE,
    created_at  TIMESTAMPTZ NOT NULL DEFAULT NOW()
);

CREATE INDEX idx_product_images_product_id ON product_images (product_id);
CREATE INDEX idx_product_images_variant_id ON product_images (variant_id);

-- Only one primary image per product
CREATE UNIQUE INDEX uq_product_primary_image
    ON product_images (product_id)
    WHERE is_primary = TRUE;

-- -------------------------------------------------------------
-- product_reviews
-- -------------------------------------------------------------
CREATE TABLE product_reviews (
    id              UUID        PRIMARY KEY DEFAULT gen_random_uuid(),
    product_id      UUID        NOT NULL REFERENCES products (id) ON DELETE CASCADE,
    user_id         UUID        NOT NULL,                     -- FK to User Service (cross-service; validated at app layer)
    order_item_id   UUID,                                     -- FK to Order Service; ensures verified purchase
    rating          SMALLINT    NOT NULL CHECK (rating BETWEEN 1 AND 5),
    title           VARCHAR(200),
    body            TEXT,
    is_verified     BOOLEAN     NOT NULL DEFAULT FALSE,       -- verified purchase
    helpful_count   INT         NOT NULL DEFAULT 0,
    is_visible      BOOLEAN     NOT NULL DEFAULT TRUE,
    created_at      TIMESTAMPTZ NOT NULL DEFAULT NOW(),
    updated_at      TIMESTAMPTZ NOT NULL DEFAULT NOW()
);

CREATE INDEX idx_reviews_product_id ON product_reviews (product_id);
CREATE INDEX idx_reviews_user_id    ON product_reviews (user_id);
CREATE UNIQUE INDEX uq_review_per_order_item ON product_reviews (order_item_id) WHERE order_item_id IS NOT NULL;

-- -------------------------------------------------------------
-- price_rules  (discounts / promotions applied at checkout)
-- -------------------------------------------------------------
CREATE TABLE price_rules (
    id              UUID           PRIMARY KEY DEFAULT gen_random_uuid(),
    code            VARCHAR(100)   UNIQUE,                -- NULL = auto-applied
    description     VARCHAR(500),
    discount_type   VARCHAR(20)    NOT NULL,              -- 'percentage' | 'fixed_amount' | 'free_shipping'
    discount_value  NUMERIC(12,2)  NOT NULL CHECK (discount_value > 0),
    min_order_value NUMERIC(12,2),
    max_uses        INT,
    uses_count      INT            NOT NULL DEFAULT 0,
    max_uses_per_user INT,
    applies_to      JSONB          NOT NULL DEFAULT '{}', -- {"product_ids":[],"category_ids":[]}
    starts_at       TIMESTAMPTZ,
    ends_at         TIMESTAMPTZ,
    is_active       BOOLEAN        NOT NULL DEFAULT TRUE,
    created_at      TIMESTAMPTZ    NOT NULL DEFAULT NOW(),
    updated_at      TIMESTAMPTZ    NOT NULL DEFAULT NOW()
);

CREATE INDEX idx_price_rules_code      ON price_rules (code) WHERE code IS NOT NULL;
CREATE INDEX idx_price_rules_is_active ON price_rules (is_active, starts_at, ends_at);

-- -------------------------------------------------------------
-- Triggers: updated_at
-- -------------------------------------------------------------
CREATE OR REPLACE FUNCTION set_updated_at()
RETURNS TRIGGER LANGUAGE plpgsql AS $$
BEGIN NEW.updated_at = NOW(); RETURN NEW; END;
$$;

CREATE TRIGGER trg_products_updated_at
    BEFORE UPDATE ON products FOR EACH ROW EXECUTE FUNCTION set_updated_at();
CREATE TRIGGER trg_variants_updated_at
    BEFORE UPDATE ON product_variants FOR EACH ROW EXECUTE FUNCTION set_updated_at();
CREATE TRIGGER trg_categories_updated_at
    BEFORE UPDATE ON categories FOR EACH ROW EXECUTE FUNCTION set_updated_at();
CREATE TRIGGER trg_reviews_updated_at
    BEFORE UPDATE ON product_reviews FOR EACH ROW EXECUTE FUNCTION set_updated_at();

-- =============================================================
-- ELASTICSEARCH INDEX MAPPING  (reference — apply via API)
-- =============================================================
/*
PUT /products
{
  "settings": {
    "analysis": {
      "analyzer": {
        "product_analyzer": {
          "type": "custom",
          "tokenizer": "standard",
          "filter": ["lowercase", "asciifolding", "product_synonyms", "porter_stem"]
        }
      },
      "filter": {
        "product_synonyms": {
          "type": "synonym",
          "synonyms_path": "analysis/synonyms.txt"
        }
      }
    }
  },
  "mappings": {
    "properties": {
      "id":           { "type": "keyword" },
      "sku_prefix":   { "type": "keyword" },
      "name":         { "type": "text", "analyzer": "product_analyzer", "boost": 3 },
      "description":  { "type": "text", "analyzer": "product_analyzer" },
      "short_desc":   { "type": "text", "analyzer": "product_analyzer", "boost": 2 },
      "slug":         { "type": "keyword" },
      "category_id":  { "type": "keyword" },
      "category_path":{ "type": "text" },
      "brand_id":     { "type": "keyword" },
      "brand_name":   { "type": "keyword" },
      "status":       { "type": "keyword" },
      "tags":         { "type": "keyword" },
      "attributes":   { "type": "object", "dynamic": true },
      "rating_avg":   { "type": "float" },
      "rating_count": { "type": "integer" },
      "variants": {
        "type": "nested",
        "properties": {
          "sku":          { "type": "keyword" },
          "price":        { "type": "float" },
          "currency":     { "type": "keyword" },
          "options":      { "type": "object", "dynamic": true },
          "in_stock":     { "type": "boolean" },
          "stock_qty":    { "type": "integer" },
          "status":       { "type": "keyword" }
        }
      },
      "created_at":   { "type": "date" },
      "updated_at":   { "type": "date" }
    }
  }
}
*/
