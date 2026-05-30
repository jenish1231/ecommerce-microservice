# Sprint 1 — Done

## Summary
Sprint 1 implemented the full end-to-end order placement flow: product listing → cart → checkout → Kafka events → CQRS MongoDB read model.

## Files Created / Modified

### Proto Contracts (`backend/proto/`)
| File | Action |
|------|--------|
| `src/ecommerce/order/v1/order.proto` | Created |
| `src/ecommerce/inventory/v1/inventory.proto` | Created |
| `src/ecommerce/payment/v1/payment.proto` | Created |
| `src/ecommerce/checkout/v1/checkout.proto` | Created |
| `src/gen/ecommerce/order/v1/` (3 files) | Generated |
| `src/gen/ecommerce/inventory/v1/` (3 files) | Generated |
| `src/gen/ecommerce/payment/v1/` (3 files) | Generated |
| `src/gen/ecommerce/checkout/v1/` (3 files) | Generated |

### order-service (`backend/order-service/`)
| File | Action |
|------|--------|
| `main.py` | Replaced stub — Zookeeper register + gRPC serve on :50053 |
| `pyproject.toml` | Updated — added ecommerce proto dep |
| `Makefile` | Created |
| `src/db.py` | Created — SQLAlchemy async + orders schema |
| `src/registry.py` | Created |
| `src/core/order/model.py` | Created — Order + OrderItem ORM models |
| `src/core/order/service.py` | Created — CreateOrder + GetOrder RPCs |
| `table.sql` | Created — DDL for orders.orders + orders.order_items |

### inventory-service (`backend/inventory-service/`)
| File | Action |
|------|--------|
| `main.py` | Created — Zookeeper register + gRPC serve on :50054 |
| `pyproject.toml` | Created |
| `.python-version` | Created |
| `Makefile` | Created |
| `Dockerfile` | Filled (was empty) |
| `src/db.py` | Created — inventory schema |
| `src/registry.py` | Created |
| `src/core/inventory/model.py` | Created — Inventory ORM model |
| `src/core/inventory/service.py` | Created — ReserveInventory (SELECT FOR UPDATE) + ReleaseInventory |
| `table.sql` | Created |
| `seed.sql` | Created — 5 demo inventory rows |

### payment-service (`backend/payment-service/`)
| File | Action |
|------|--------|
| `main.py` | Created — Zookeeper register + gRPC serve on :50055 |
| `pyproject.toml` | Created |
| `.python-version` | Created |
| `Makefile` | Created |
| `Dockerfile` | Filled (was empty) |
| `src/registry.py` | Created |
| `src/core/payment/service.py` | Created — mock ProcessPayment (always succeeds) |

### checkout-service (`backend/checkout-service/`)
| File | Action |
|------|--------|
| `main.py` | Created — Zookeeper discovery + wait for downstream services + serve on :50056 |
| `pyproject.toml` | Created |
| `.python-version` | Created |
| `Makefile` | Created |
| `Dockerfile` | Filled (was empty) |
| `src/registry.py` | Created |
| `src/checkout/service.py` | Created — PlaceOrder saga: order→inventory→payment→Kafka |

### gateway (`backend/gateway/`)
| File | Action |
|------|--------|
| `main.py` | Modified — added CORS middleware + orders router |
| `grpc_clients.py` | Modified — added checkout channel + stub + FAILED_PRECONDITION mapping |
| `dependencies.py` | Modified — added CheckoutStub |
| `routers/orders.py` | Created — POST /api/orders endpoint |

### workers (`backend/workers/`)
| File | Action |
|------|--------|
| `order.py` | Replaced — confluent_kafka Consumer, proper poll loop, all 3 event types |
| `main.py` | Updated — calls run_order_consumer() |

### frontend (`frontend/`)
| File | Action |
|------|--------|
| `package.json` | Created |
| `tsconfig.json` | Created |
| `next.config.ts` | Created |
| `tailwind.config.ts` | Created |
| `postcss.config.mjs` | Created |
| `src/app/globals.css` | Created |
| `src/app/layout.tsx` | Created — nav bar with Products/Cart/Checkout links |
| `src/app/page.tsx` | Created — product listing with skeleton loader |
| `src/app/cart/page.tsx` | Created — cart with quantity controls |
| `src/app/checkout/page.tsx` | Created — checkout with user picker + place order |
| `src/app/order-success/page.tsx` | Created — success page with order_id |
| `src/components/ProductCard.tsx` | Created |
| `src/components/CartItem.tsx` | Created |
| `src/lib/api.ts` | Created — typed API client for gateway |
| `src/store/cart.ts` | Created — Zustand persisted cart store |

### Project Root
| File | Action |
|------|--------|
| `PROJECT_BRIEF.md` | Created |

## Architecture Decisions

1. **checkout-service Zookeeper pattern**: Used `@zk.ChildrenWatch` per downstream service (same as gateway) + an `asyncio.wait_for_channels()` helper that polls until all 3 downstream channels are discovered. This ensures checkout-service won't start serving until order/inventory/payment are all reachable.

2. **inventory.ReserveInventory rollback**: Used `session.begin()` context manager for implicit transaction. On `quantity_available < requested`, called `session.rollback()` and returned `success=False` without raising — this is the most correct pattern for saga compensations (caller decides).

3. **Frontend**: Manually bootstrapped Next.js 15 (App Router) because `create-next-app` prompts interactively. All 5 routes build cleanly (`npm run build` passes with 0 errors).

4. **Cart persistence**: Zustand `persist` middleware saves cart to `localStorage` under key `ecomm-cart`. Cart survives page refresh.

5. **Demo prices**: Products from the catalog don't have prices in the proto (they're variants in product-service). The frontend assigns deterministic prices from a `DEMO_PRICES` array by index — a reasonable placeholder until variant pricing is wired up.

## Pre-conditions to Run (not in scope for this sprint)

1. Run `backend/order-service/table.sql` against PostgreSQL to create `orders` schema + tables
2. Run `backend/inventory-service/table.sql` + `seed.sql` against PostgreSQL
3. MongoDB must be running (`mongodb://localhost:27017`)
4. All services registered in Zookeeper before gateway starts
5. Start order: Zookeeper → Kafka → order-service → inventory-service → payment-service → checkout-service → gateway → frontend

## Next Sprint Suggestions

- Docker Compose updates to include all new services + MongoDB
- Integration smoke test (`curl POST /api/orders`)
- Auth/JWT middleware on gateway
- Order history page fetching from MongoDB read model
- Real product variant pricing in checkout
