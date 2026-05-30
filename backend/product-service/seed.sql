-- =============================================================
-- PRODUCT SERVICE — Seed / Mock Data
-- Run AFTER table.sql
-- =============================================================

-- ── categories ────────────────────────────────────────────────────────────────
-- Root nodes
INSERT INTO categories (id, slug, name, description, path, image_url, sort_order) VALUES
  ('00000001-0000-0000-0000-000000000001', 'electronics',   'Electronics',   'Gadgets, devices and tech accessories',   'electronics',          'https://cdn.mock.io/cat/electronics.jpg',   1),
  ('00000001-0000-0000-0000-000000000002', 'clothing',      'Clothing',      'Apparel for men, women and kids',          'clothing',             'https://cdn.mock.io/cat/clothing.jpg',      2),
  ('00000001-0000-0000-0000-000000000003', 'home-garden',   'Home & Garden', 'Furniture, décor and outdoor essentials',  'home_garden',          'https://cdn.mock.io/cat/home.jpg',          3);

-- Electronics sub-categories
INSERT INTO categories (id, slug, name, description, path, sort_order) VALUES
  ('00000001-0000-0000-0000-000000000010', 'smartphones',   'Smartphones',   'Android and iOS phones',                   'electronics.smartphones',   1),
  ('00000001-0000-0000-0000-000000000011', 'laptops',       'Laptops',       'Ultrabooks, gaming laptops and workstations', 'electronics.laptops',    2),
  ('00000001-0000-0000-0000-000000000012', 'headphones',    'Headphones',    'Over-ear, in-ear and wireless headsets',   'electronics.headphones',    3);

-- Clothing sub-categories
INSERT INTO categories (id, slug, name, description, path, sort_order) VALUES
  ('00000001-0000-0000-0000-000000000020', 'sneakers',      'Sneakers',      'Athletic and lifestyle sneakers',          'clothing.sneakers',    1),
  ('00000001-0000-0000-0000-000000000021', 'tshirts',       'T-Shirts',      'Casual and graphic tees',                  'clothing.tshirts',     2),
  ('00000001-0000-0000-0000-000000000022', 'jeans',         'Jeans',         'Slim, straight and bootcut denim',         'clothing.jeans',       3);

-- ── brands ────────────────────────────────────────────────────────────────────
INSERT INTO brands (id, slug, name, logo_url) VALUES
  ('00000002-0000-0000-0000-000000000001', 'apple',    'Apple',    'https://cdn.mock.io/brands/apple.svg'),
  ('00000002-0000-0000-0000-000000000002', 'samsung',  'Samsung',  'https://cdn.mock.io/brands/samsung.svg'),
  ('00000002-0000-0000-0000-000000000003', 'sony',     'Sony',     'https://cdn.mock.io/brands/sony.svg'),
  ('00000002-0000-0000-0000-000000000004', 'nike',     'Nike',     'https://cdn.mock.io/brands/nike.svg'),
  ('00000002-0000-0000-0000-000000000005', 'levis',    'Levi''s',  'https://cdn.mock.io/brands/levis.svg'),
  ('00000002-0000-0000-0000-000000000006', 'dell',     'Dell',     'https://cdn.mock.io/brands/dell.svg');

-- ── products ──────────────────────────────────────────────────────────────────
INSERT INTO products (
  id, sku_prefix, name, slug, description, short_desc,
  category_id, brand_id, status,
  tags, attributes, rating_avg, rating_count,
  is_digital, requires_shipping
) VALUES
  -- iPhone 15 Pro
  (
    '00000003-0000-0000-0000-000000000001',
    'APL-IP15P',
    'Apple iPhone 15 Pro',
    'apple-iphone-15-pro',
    'The iPhone 15 Pro features a titanium design, the A17 Pro chip, and a pro camera system with 48MP main, 12MP ultrawide and 12MP 3x telephoto.',
    'Titanium. A17 Pro chip. Pro camera system.',
    '00000001-0000-0000-0000-000000000010',  -- smartphones
    '00000002-0000-0000-0000-000000000001',  -- Apple
    'active',
    ARRAY['apple','iphone','smartphone','5g','titanium'],
    '{"chip":"A17 Pro","os":"iOS 17","display":"6.1-inch Super Retina XDR","5g":true}'::jsonb,
    4.80, 2341,
    FALSE, FALSE
  ),
  -- Samsung Galaxy S24 Ultra
  (
    '00000003-0000-0000-0000-000000000002',
    'SAM-GS24U',
    'Samsung Galaxy S24 Ultra',
    'samsung-galaxy-s24-ultra',
    'Galaxy S24 Ultra combines an integrated S Pen, a 200MP camera, and the Snapdragon 8 Gen 3 chip into a titanium frame.',
    'The ultimate Galaxy with built-in S Pen.',
    '00000001-0000-0000-0000-000000000010',  -- smartphones
    '00000002-0000-0000-0000-000000000002',  -- Samsung
    'active',
    ARRAY['samsung','android','smartphone','s-pen','titanium'],
    '{"chip":"Snapdragon 8 Gen 3","os":"Android 14","display":"6.8-inch Dynamic AMOLED 2X","s_pen":true}'::jsonb,
    4.70, 1874,
    FALSE, FALSE
  ),
  -- Sony WH-1000XM5
  (
    '00000003-0000-0000-0000-000000000003',
    'SNY-WH1000',
    'Sony WH-1000XM5 Wireless Headphones',
    'sony-wh-1000xm5',
    'Industry-leading noise cancellation meets exceptional sound quality in Sony''s flagship over-ear headphones.',
    'Industry-leading noise cancellation.',
    '00000001-0000-0000-0000-000000000012',  -- headphones
    '00000002-0000-0000-0000-000000000003',  -- Sony
    'active',
    ARRAY['sony','headphones','noise-cancelling','wireless','bluetooth'],
    '{"driver":"30mm","frequency_hz":"4-40000","battery_hours":30,"multipoint":true}'::jsonb,
    4.60, 987,
    FALSE, FALSE
  ),
  -- Dell XPS 15
  (
    '00000003-0000-0000-0000-000000000004',
    'DEL-XPS15',
    'Dell XPS 15 (9560)',
    'dell-xps-15-9560',
    'The Dell XPS 15 delivers exceptional performance in a compact aluminium chassis with a stunning InfinityEdge display.',
    'Stunning display. Incredible performance.',
    '00000001-0000-0000-0000-000000000011',  -- laptops
    '00000002-0000-0000-0000-000000000006',  -- Dell
    'active',
    ARRAY['dell','laptop','ultrabook','4k','oled'],
    '{"cpu":"Intel Core Ultra 9 185H","gpu":"NVIDIA RTX 4060","display":"15.6-inch OLED","touchscreen":true}'::jsonb,
    4.50, 634,
    FALSE, TRUE
  ),
  -- Nike Air Max 270
  (
    '00000003-0000-0000-0000-000000000005',
    'NK-AM270',
    'Nike Air Max 270',
    'nike-air-max-270',
    'The Nike Air Max 270 delivers unrivalled cushioning and a bold silhouette inspired by the Air Max 180 and Air Max 93.',
    'Max air cushioning. Iconic style.',
    '00000001-0000-0000-0000-000000000020',  -- sneakers
    '00000002-0000-0000-0000-000000000004',  -- Nike
    'active',
    ARRAY['nike','sneakers','air-max','running','lifestyle'],
    '{"upper":"mesh","sole":"rubber","closure":"lace-up","gender":"unisex"}'::jsonb,
    4.40, 3102,
    FALSE, TRUE
  ),
  -- Levi's 501 Original
  (
    '00000003-0000-0000-0000-000000000006',
    'LVI-501',
    'Levi''s 501 Original Fit Jeans',
    'levis-501-original-fit-jeans',
    'The original jean since 1873. A straight leg, button fly, and signature five-pocket styling.',
    'The original jean since 1873.',
    '00000001-0000-0000-0000-000000000022',  -- jeans
    '00000002-0000-0000-0000-000000000005',  -- Levi's
    'active',
    ARRAY['levis','jeans','denim','classic','straight-fit'],
    '{"fit":"straight","rise":"mid","fly":"button","fabric":"100% cotton denim"}'::jsonb,
    4.30, 5671,
    FALSE, TRUE
  ),
  -- Draft product (not yet published)
  (
    '00000003-0000-0000-0000-000000000007',
    'APL-MBA16',
    'Apple MacBook Air 16"',
    'apple-macbook-air-16',
    'Coming soon: the largest MacBook Air ever.',
    'The biggest MacBook Air.',
    '00000001-0000-0000-0000-000000000011',  -- laptops
    '00000002-0000-0000-0000-000000000001',  -- Apple
    'draft',
    ARRAY['apple','macbook','laptop','m4'],
    '{"chip":"M4","display":"16-inch Liquid Retina"}'::jsonb,
    0.00, 0,
    FALSE, TRUE
  );

-- ── product_variants ──────────────────────────────────────────────────────────
INSERT INTO product_variants (
  id, product_id, sku, name, price, compare_price,
  currency, weight_grams, options, status, sort_order
) VALUES
  -- iPhone 15 Pro variants (storage)
  ('00000004-0000-0000-0000-000000000001', '00000003-0000-0000-0000-000000000001', 'APL-IP15P-128-BLK', 'Black Titanium / 128 GB',  999.00, NULL,    'USD', 187, '{"color":"Black Titanium","storage":"128 GB"}'::jsonb,  'active', 1),
  ('00000004-0000-0000-0000-000000000002', '00000003-0000-0000-0000-000000000001', 'APL-IP15P-256-BLK', 'Black Titanium / 256 GB', 1099.00, NULL,    'USD', 187, '{"color":"Black Titanium","storage":"256 GB"}'::jsonb,  'active', 2),
  ('00000004-0000-0000-0000-000000000003', '00000003-0000-0000-0000-000000000001', 'APL-IP15P-512-WHT', 'White Titanium / 512 GB', 1299.00, NULL,    'USD', 187, '{"color":"White Titanium","storage":"512 GB"}'::jsonb,  'active', 3),
  ('00000004-0000-0000-0000-000000000004', '00000003-0000-0000-0000-000000000001', 'APL-IP15P-1TB-WHT', 'White Titanium / 1 TB',   1499.00, NULL,    'USD', 187, '{"color":"White Titanium","storage":"1 TB"}'::jsonb,    'active', 4),

  -- Samsung Galaxy S24 Ultra variants
  ('00000004-0000-0000-0000-000000000011', '00000003-0000-0000-0000-000000000002', 'SAM-GS24U-256-BLK', 'Titanium Black / 256 GB',  1199.00, NULL,   'USD', 232, '{"color":"Titanium Black","storage":"256 GB"}'::jsonb,  'active', 1),
  ('00000004-0000-0000-0000-000000000012', '00000003-0000-0000-0000-000000000002', 'SAM-GS24U-512-GRY', 'Titanium Gray / 512 GB',   1379.00, NULL,   'USD', 232, '{"color":"Titanium Gray","storage":"512 GB"}'::jsonb,   'active', 2),

  -- Sony WH-1000XM5 variants (colour)
  ('00000004-0000-0000-0000-000000000021', '00000003-0000-0000-0000-000000000003', 'SNY-WH1000-BLK', 'Black',   349.99, 399.99, 'USD', 250, '{"color":"Black"}'::jsonb,  'active', 1),
  ('00000004-0000-0000-0000-000000000022', '00000003-0000-0000-0000-000000000003', 'SNY-WH1000-SLV', 'Silver',  349.99, 399.99, 'USD', 250, '{"color":"Silver"}'::jsonb, 'active', 2),

  -- Dell XPS 15 variants (RAM/storage)
  ('00000004-0000-0000-0000-000000000031', '00000003-0000-0000-0000-000000000004', 'DEL-XPS15-16-512',  '16 GB RAM / 512 GB SSD',  1599.00, 1799.00, 'USD', 1855, '{"ram":"16 GB","storage":"512 GB SSD"}'::jsonb, 'active', 1),
  ('00000004-0000-0000-0000-000000000032', '00000003-0000-0000-0000-000000000004', 'DEL-XPS15-32-1TB',  '32 GB RAM / 1 TB SSD',    1999.00, 2199.00, 'USD', 1855, '{"ram":"32 GB","storage":"1 TB SSD"}'::jsonb,   'active', 2),
  ('00000004-0000-0000-0000-000000000033', '00000003-0000-0000-0000-000000000004', 'DEL-XPS15-64-2TB',  '64 GB RAM / 2 TB SSD',    2599.00, NULL,    'USD', 1855, '{"ram":"64 GB","storage":"2 TB SSD"}'::jsonb,   'active', 3),

  -- Nike Air Max 270 variants (size / colour)
  ('00000004-0000-0000-0000-000000000041', '00000003-0000-0000-0000-000000000005', 'NK-AM270-BLK-9',  'Black / US 9',   150.00, NULL, 'USD', 380, '{"color":"Black/White","size_us":"9"}'::jsonb,  'active', 1),
  ('00000004-0000-0000-0000-000000000042', '00000003-0000-0000-0000-000000000005', 'NK-AM270-BLK-10', 'Black / US 10',  150.00, NULL, 'USD', 400, '{"color":"Black/White","size_us":"10"}'::jsonb, 'active', 2),
  ('00000004-0000-0000-0000-000000000043', '00000003-0000-0000-0000-000000000005', 'NK-AM270-WHT-9',  'White / US 9',   150.00, NULL, 'USD', 380, '{"color":"White/Grey","size_us":"9"}'::jsonb,   'active', 3),
  ('00000004-0000-0000-0000-000000000044', '00000003-0000-0000-0000-000000000005', 'NK-AM270-RED-11', 'Red / US 11',    150.00, NULL, 'USD', 420, '{"color":"University Red","size_us":"11"}'::jsonb, 'inactive', 4),

  -- Levi's 501 variants (size)
  ('00000004-0000-0000-0000-000000000051', '00000003-0000-0000-0000-000000000006', 'LVI-501-30X30', '30W x 30L', 69.50, 89.50, 'USD', 650, '{"waist":"30","length":"30"}'::jsonb, 'active', 1),
  ('00000004-0000-0000-0000-000000000052', '00000003-0000-0000-0000-000000000006', 'LVI-501-32X32', '32W x 32L', 69.50, 89.50, 'USD', 700, '{"waist":"32","length":"32"}'::jsonb, 'active', 2),
  ('00000004-0000-0000-0000-000000000053', '00000003-0000-0000-0000-000000000006', 'LVI-501-34X32', '34W x 32L', 69.50, 89.50, 'USD', 730, '{"waist":"34","length":"32"}'::jsonb, 'active', 3),
  ('00000004-0000-0000-0000-000000000054', '00000003-0000-0000-0000-000000000006', 'LVI-501-36X34', '36W x 34L', 69.50, 89.50, 'USD', 760, '{"waist":"36","length":"34"}'::jsonb, 'active', 4);

-- ── product_images ────────────────────────────────────────────────────────────
INSERT INTO product_images (id, product_id, variant_id, url, alt_text, sort_order, is_primary) VALUES
  -- iPhone 15 Pro
  ('00000005-0000-0000-0000-000000000001', '00000003-0000-0000-0000-000000000001', NULL,                                        'https://cdn.mock.io/products/iphone15pro/main.jpg',     'iPhone 15 Pro front view',    0, TRUE),
  ('00000005-0000-0000-0000-000000000002', '00000003-0000-0000-0000-000000000001', NULL,                                        'https://cdn.mock.io/products/iphone15pro/back.jpg',     'iPhone 15 Pro back view',     1, FALSE),
  ('00000005-0000-0000-0000-000000000003', '00000003-0000-0000-0000-000000000001', '00000004-0000-0000-0000-000000000001',      'https://cdn.mock.io/products/iphone15pro/blk-128.jpg',  'Black Titanium 128 GB',       2, FALSE),
  ('00000005-0000-0000-0000-000000000004', '00000003-0000-0000-0000-000000000001', '00000004-0000-0000-0000-000000000003',      'https://cdn.mock.io/products/iphone15pro/wht-512.jpg',  'White Titanium 512 GB',       3, FALSE),

  -- Samsung Galaxy S24 Ultra
  ('00000005-0000-0000-0000-000000000011', '00000003-0000-0000-0000-000000000002', NULL,                                        'https://cdn.mock.io/products/s24ultra/main.jpg',        'Galaxy S24 Ultra front view', 0, TRUE),
  ('00000005-0000-0000-0000-000000000012', '00000003-0000-0000-0000-000000000002', NULL,                                        'https://cdn.mock.io/products/s24ultra/side.jpg',        'Galaxy S24 Ultra with S Pen', 1, FALSE),

  -- Sony headphones
  ('00000005-0000-0000-0000-000000000021', '00000003-0000-0000-0000-000000000003', NULL,                                        'https://cdn.mock.io/products/wh1000xm5/main.jpg',       'Sony WH-1000XM5 black',       0, TRUE),
  ('00000005-0000-0000-0000-000000000022', '00000003-0000-0000-0000-000000000003', '00000004-0000-0000-0000-000000000022',      'https://cdn.mock.io/products/wh1000xm5/silver.jpg',     'Sony WH-1000XM5 silver',      1, FALSE),

  -- Dell XPS 15
  ('00000005-0000-0000-0000-000000000031', '00000003-0000-0000-0000-000000000004', NULL,                                        'https://cdn.mock.io/products/xps15/main.jpg',           'Dell XPS 15 open',            0, TRUE),
  ('00000005-0000-0000-0000-000000000032', '00000003-0000-0000-0000-000000000004', NULL,                                        'https://cdn.mock.io/products/xps15/closed.jpg',         'Dell XPS 15 closed',          1, FALSE),

  -- Nike Air Max 270
  ('00000005-0000-0000-0000-000000000041', '00000003-0000-0000-0000-000000000005', NULL,                                        'https://cdn.mock.io/products/am270/main.jpg',           'Nike Air Max 270 side',       0, TRUE),
  ('00000005-0000-0000-0000-000000000042', '00000003-0000-0000-0000-000000000005', NULL,                                        'https://cdn.mock.io/products/am270/sole.jpg',           'Nike Air Max 270 sole',       1, FALSE),
  ('00000005-0000-0000-0000-000000000043', '00000003-0000-0000-0000-000000000005', '00000004-0000-0000-0000-000000000043',      'https://cdn.mock.io/products/am270/white.jpg',          'Nike Air Max 270 white',      2, FALSE),

  -- Levi's 501
  ('00000005-0000-0000-0000-000000000051', '00000003-0000-0000-0000-000000000006', NULL,                                        'https://cdn.mock.io/products/levi501/main.jpg',         'Levi''s 501 front',           0, TRUE),
  ('00000005-0000-0000-0000-000000000052', '00000003-0000-0000-0000-000000000006', NULL,                                        'https://cdn.mock.io/products/levi501/back.jpg',         'Levi''s 501 back',            1, FALSE);

-- ── product_reviews ───────────────────────────────────────────────────────────
-- user_id / order_item_id are cross-service refs; using plausible mock UUIDs
INSERT INTO product_reviews (
  id, product_id, user_id, order_item_id, rating, title, body,
  is_verified, helpful_count, is_visible
) VALUES
  -- iPhone 15 Pro reviews
  ('00000006-0000-0000-0000-000000000001', '00000003-0000-0000-0000-000000000001',
   'aaaaaaaa-0000-0000-0000-000000000001', 'bbbbbbbb-0000-0000-0000-000000000001',
   5, 'Best iPhone yet', 'The titanium build feels premium and the camera is phenomenal. Battery life is a big improvement over the 14 Pro.', TRUE, 142, TRUE),

  ('00000006-0000-0000-0000-000000000002', '00000003-0000-0000-0000-000000000001',
   'aaaaaaaa-0000-0000-0000-000000000002', 'bbbbbbbb-0000-0000-0000-000000000002',
   4, 'Great phone, expensive', 'Excellent performance and display. Wish the base storage was 256 GB at this price point.', TRUE, 87, TRUE),

  ('00000006-0000-0000-0000-000000000003', '00000003-0000-0000-0000-000000000001',
   'aaaaaaaa-0000-0000-0000-000000000003', NULL,
   5, 'Switched from Android', 'Never thought I''d say this but iOS 17 is buttery smooth. No regrets.', FALSE, 54, TRUE),

  -- Samsung Galaxy S24 Ultra reviews
  ('00000006-0000-0000-0000-000000000011', '00000003-0000-0000-0000-000000000002',
   'aaaaaaaa-0000-0000-0000-000000000004', 'bbbbbbbb-0000-0000-0000-000000000011',
   5, 'S Pen is a game changer', 'The S Pen integration with AI features makes note-taking and sketching incredibly natural. Camera zoom is unreal.', TRUE, 203, TRUE),

  ('00000006-0000-0000-0000-000000000012', '00000003-0000-0000-0000-000000000002',
   'aaaaaaaa-0000-0000-0000-000000000005', NULL,
   4, 'Powerful but heavy', 'Amazing specs and display but 232g is noticeable. Galaxy AI features are genuinely useful though.', FALSE, 66, TRUE),

  -- Sony WH-1000XM5 reviews
  ('00000006-0000-0000-0000-000000000021', '00000003-0000-0000-0000-000000000003',
   'aaaaaaaa-0000-0000-0000-000000000006', 'bbbbbbbb-0000-0000-0000-000000000021',
   5, 'Best ANC headphones on the market', 'The noise cancellation on these is witchcraft. I can''t hear a thing on the subway. Sound quality is warm and detailed.', TRUE, 315, TRUE),

  ('00000006-0000-0000-0000-000000000022', '00000003-0000-0000-0000-000000000003',
   'aaaaaaaa-0000-0000-0000-000000000007', NULL,
   4, 'Great but no 3.5mm jack', 'Sound and ANC are class-leading. Losing the headphone jack from the XM4 was a step back for audiophiles, though.', FALSE, 91, TRUE),

  -- Dell XPS 15 reviews
  ('00000006-0000-0000-0000-000000000031', '00000003-0000-0000-0000-000000000004',
   'aaaaaaaa-0000-0000-0000-000000000008', 'bbbbbbbb-0000-0000-0000-000000000031',
   5, 'Dream workstation', 'The OLED display is jaw-dropping for photo editing. Runs cool and the keyboard is fantastic. Worth every penny.', TRUE, 178, TRUE),

  ('00000006-0000-0000-0000-000000000032', '00000003-0000-0000-0000-000000000004',
   'aaaaaaaa-0000-0000-0000-000000000009', NULL,
   3, 'Fan noise under load', 'Great display and build quality but fans spin loud during video exports. Acceptable for day-to-day use.', FALSE, 44, TRUE),

  -- Nike Air Max 270 reviews
  ('00000006-0000-0000-0000-000000000041', '00000003-0000-0000-0000-000000000005',
   'aaaaaaaa-0000-0000-0000-000000000010', 'bbbbbbbb-0000-0000-0000-000000000041',
   5, 'Most comfortable sneaker I own', 'The air unit under the heel is massive and incredibly cushioned. Fits true to size.', TRUE, 429, TRUE),

  ('00000006-0000-0000-0000-000000000042', '00000003-0000-0000-0000-000000000005',
   'aaaaaaaa-0000-0000-0000-000000000011', NULL,
   4, 'Stylish and light', 'Love the look and the cushioning. Gets dirty easily if you go for the white colourway.', FALSE, 113, TRUE),

  -- Levi's 501 reviews
  ('00000006-0000-0000-0000-000000000051', '00000003-0000-0000-0000-000000000006',
   'aaaaaaaa-0000-0000-0000-000000000012', 'bbbbbbbb-0000-0000-0000-000000000051',
   5, 'Classic for a reason', 'Been wearing 501s for 15 years. Consistent sizing, durable denim, and they only get better with age.', TRUE, 512, TRUE),

  ('00000006-0000-0000-0000-000000000052', '00000003-0000-0000-0000-000000000006',
   'aaaaaaaa-0000-0000-0000-000000000013', NULL,
   3, 'Size up', 'Denim is stiff out of the box and runs a little small. Size up one waist. After a few washes they fit perfectly.', FALSE, 230, TRUE);

-- ── price_rules ───────────────────────────────────────────────────────────────
INSERT INTO price_rules (
  id, code, description,
  discount_type, discount_value, min_order_value,
  max_uses, uses_count, max_uses_per_user,
  applies_to, starts_at, ends_at, is_active
) VALUES
  -- 10% off everything
  (
    '00000007-0000-0000-0000-000000000001',
    'WELCOME10',
    '10% off your first order',
    'percentage', 10.00, 50.00,
    5000, 1247, 1,
    '{"product_ids":[],"category_ids":[]}'::jsonb,
    '2024-01-01 00:00:00+00', '2026-12-31 23:59:59+00',
    TRUE
  ),
  -- $25 off electronics over $500
  (
    '00000007-0000-0000-0000-000000000002',
    'TECH25',
    '$25 off electronics orders over $500',
    'fixed_amount', 25.00, 500.00,
    NULL, 834, 2,
    '{"product_ids":[],"category_ids":["00000001-0000-0000-0000-000000000001"]}'::jsonb,
    '2025-01-01 00:00:00+00', '2026-06-30 23:59:59+00',
    TRUE
  ),
  -- Free shipping (auto-applied, no code)
  (
    '00000007-0000-0000-0000-000000000003',
    NULL,
    'Free shipping on orders over $75',
    'free_shipping', 1.00, 75.00,
    NULL, 9821, NULL,
    '{"product_ids":[],"category_ids":[]}'::jsonb,
    '2024-06-01 00:00:00+00', NULL,
    TRUE
  ),
  -- 20% off Nike (expired)
  (
    '00000007-0000-0000-0000-000000000004',
    'NIKE20',
    '20% off Nike products — Flash sale',
    'percentage', 20.00, NULL,
    1000, 1000, 1,
    '{"product_ids":["00000003-0000-0000-0000-000000000005"],"category_ids":[]}'::jsonb,
    '2025-03-01 00:00:00+00', '2025-03-07 23:59:59+00',
    FALSE
  ),
  -- 15% off jeans
  (
    '00000007-0000-0000-0000-000000000005',
    'DENIM15',
    '15% off all jeans',
    'percentage', 15.00, NULL,
    NULL, 456, 1,
    '{"product_ids":[],"category_ids":["00000001-0000-0000-0000-000000000022"]}'::jsonb,
    '2025-09-01 00:00:00+00', '2026-08-31 23:59:59+00',
    TRUE
  );
