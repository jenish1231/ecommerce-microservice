# 🛒 E-Commerce Microservices Platform

A learning project demonstrating microservices architecture with gRPC, Kafka event streaming, CQRS pattern, and a Next.js frontend.

---

## Architecture Overview

```
┌─────────────────────────────────────────────────────────────────┐
│  Browser (Next.js 15)  :3000                                    │
│  Product listing → Cart (Zustand) → Checkout → Order Success    │
└────────────────────────────┬────────────────────────────────────┘
                             │ HTTP REST
┌────────────────────────────▼────────────────────────────────────┐
│  API Gateway (FastAPI)  :8000                                   │
│  Service discovery via Zookeeper                                │
└────┬──────────────┬────────────────┬───────────────────────────┘
     │ gRPC         │ gRPC           │ gRPC
┌────▼────┐  ┌──────▼──────┐  ┌─────▼──────────────────────────┐
│product  │  │   user      │  │  checkout-service (Orchestrator)│
│service  │  │  service    │  │  PlaceOrder Saga                │
│:50051   │  │  :50052     │  │  :50056                         │
└─────────┘  └─────────────┘  └───┬──────────┬─────────────────┘
                                  │ gRPC     │ gRPC
                             ┌────▼────┐ ┌───▼────────┐
                             │  order  │ │ inventory  │
                             │ service │ │  service   │
                             │ :50053  │ │  :50054    │
                             └────┬────┘ └────────────┘
                                  │ gRPC
                             ┌────▼──────────┐
                             │    payment    │
                             │  service      │
                             │  :50055 (mock)│
                             └───────────────┘

                    Kafka (order-events-topic)
                             │
                    ┌────────▼────────┐
                    │   CQRS Worker   │
                    │  (confluent-    │
                    │   kafka)        │
                    └────────┬────────┘
                             │
                    ┌────────▼────────┐
                    │    MongoDB      │
                    │  Read Model     │
                    │  :27017         │
                    └─────────────────┘
```

---

## Services

| Service | Port | Tech | Role |
|---|---|---|---|
| `frontend` | 3000 | Next.js 15, Tailwind, Zustand | UI |
| `gateway` | 8000 | FastAPI | HTTP → gRPC proxy, Zookeeper discovery |
| `product-service` | 50051 | gRPC, PostgreSQL | Product & brand CRUD, Kafka producer |
| `user-service` | 50052 | gRPC, PostgreSQL | User listing & detail |
| `order-service` | 50053 | gRPC, PostgreSQL | Order write-side (CreateOrder, GetOrder) |
| `inventory-service` | 50054 | gRPC, PostgreSQL | Inventory reservation (SELECT FOR UPDATE) |
| `payment-service` | 50055 | gRPC (mock) | Payment processing stub |
| `checkout-service` | 50056 | gRPC, Kafka | PlaceOrder saga orchestrator |
| `workers` | — | confluent-kafka, MongoDB | CQRS Kafka → MongoDB read model |

## Infrastructure

| Service | Port | Purpose |
|---|---|---|
| PostgreSQL | 5433 | Single DB, separate schemas per service |
| Zookeeper | 2181 | gRPC service discovery |
| Kafka | 9092 | Event streaming (KRaft mode) |
| MongoDB | 27017 | CQRS read model |
| Kafka UI | 8080 | Kafka topic browser |
| pgAdmin | 5050 | PostgreSQL admin UI |
| Mongo Express | 8081 | MongoDB admin UI |

---

## Order Placement Flow

```
POST /api/orders
  → gateway
  → checkout-service.PlaceOrder (gRPC)
      1. order-service.CreateOrder    → PostgreSQL (orders schema)
      2. inventory-service.ReserveInventory  → PostgreSQL (SELECT FOR UPDATE)
      3. payment-service.ProcessPayment      → mock (always succeeds)
      4. Kafka publish: OrderCreated, InventoryReserved, PaymentSuccessful
      5. Return { order_id, status: "CONFIRMED" }
  ← HTTP 200

Kafka consumer (workers):
  order-events-topic → MongoDB ecommerce_read_db.orders_view (upserts)
```

**Compensating transaction:** If payment fails → `ReleaseInventory` is called before aborting.

---

## CQRS Pattern

| Side | Path | Storage |
|---|---|---|
| **Write** | HTTP POST → gateway → checkout → order-service | PostgreSQL |
| **Read** | Kafka consumer → workers | MongoDB |

---

## Key Patterns

- **Service Discovery** — Services register ephemeral sequential nodes in Zookeeper at `/services/{name}/instance-N`. Gateway watches these and opens gRPC channels automatically.
- **Proto-first** — All gRPC contracts live in `backend/proto/`, generated with `buf`. Consumed as an editable local package by all services.
- **Dual Kafka listeners** — `localhost:9092` for host access, `kafka:9094` for inter-container communication.
- **DB schema isolation** — All services share one PostgreSQL database but use separate schemas (`products`, `users`, `orders`, `inventory`).

---

## Project Structure

```
├── backend/
│   ├── gateway/            # FastAPI API gateway
│   ├── product-service/    # gRPC + PostgreSQL (products schema)
│   ├── user-service/       # gRPC + PostgreSQL (users schema)
│   ├── order-service/      # gRPC + PostgreSQL (orders schema)
│   ├── inventory-service/  # gRPC + PostgreSQL (inventory schema)
│   ├── payment-service/    # gRPC mock
│   ├── checkout-service/   # gRPC orchestrator + Kafka producer
│   ├── workers/            # Kafka consumer → MongoDB CQRS
│   ├── proto/              # Shared protobuf contracts (own git repo)
│   └── db-init/            # One-shot schema + table initialisation
├── frontend/               # Next.js 15 app
├── docs/                   # Sprint plans and progress
├── docker-compose.yml
└── PROJECT_BRIEF.md
```

---

## Quick Start

### Prerequisites

- [Docker](https://docs.docker.com/get-docker/) & Docker Compose
- [uv](https://github.com/astral-sh/uv) (Python package manager) — for local development only
- [Node.js 20+](https://nodejs.org/) — for local frontend development only

### Run Everything with Docker

```bash
# Start all 17 services (infra + backends + frontend)
docker compose up --build

# Or use watch mode for hot-reload during development
docker compose watch
```

Services become available once the `db-init` container completes (creates all schemas and seeds data).

| URL | Description |
|---|---|
| http://localhost:3000 | Frontend (product listing, cart, checkout) |
| http://localhost:8000/docs | Gateway API docs (Swagger UI) |
| http://localhost:8080 | Kafka UI |
| http://localhost:5050 | pgAdmin (email: `admin@admin.com`, pass: `admin`) |
| http://localhost:8081 | Mongo Express |

---

## Local Development (without Docker)

### 1. Start infrastructure only

```bash
docker compose up ecom-db zookeeper kafka mongodb db-init -d
```

### 2. Generate protobuf stubs

```bash
cd backend/proto
make gen-all   # runs buf generate + gen_init_py.sh
```

### 3. Run a backend service

```bash
cd backend/product-service
uv sync
uv run python main.py
```

Set environment variables as needed:

```bash
ZOOKEEPER_HOST=localhost:2181 \
SERVICE_HOST=localhost \
DATABASE_URL=postgresql+asyncpg://postgres:postgres@localhost:5433/ecom-db \
KAFKA_BOOTSTRAP_SERVERS=localhost:9092 \
uv run python main.py
```

### 4. Run the gateway

```bash
cd backend/gateway
ZOOKEEPER_HOST=localhost:2181 FRONTEND_URL=http://localhost:3000 uv run fastapi dev main.py
```

### 5. Run the frontend

```bash
cd frontend
npm install
npm run dev   # http://localhost:3000
```

---

## API Reference

### Gateway REST Endpoints

| Method | Path | Description |
|---|---|---|
| `GET` | `/api/products` | List all active products with variants |
| `GET` | `/api/products/{id}` | Get single product |
| `GET` | `/api/brands` | List all brands |
| `GET` | `/api/users` | List all users |
| `GET` | `/api/users/{id}` | Get user by ID |
| `POST` | `/api/orders` | Place a new order (triggers PlaceOrder saga) |

### POST /api/orders

**Request body:**
```json
{
  "user_id": "uuid",
  "items": [
    { "product_id": "uuid", "variant_id": "uuid", "quantity": 1, "unit_price": 999.00 }
  ]
}
```

**Response:**
```json
{ "order_id": "uuid", "status": "CONFIRMED" }
```

---

## Kafka Events

**Topic:** `order-events-topic`

| Event type | Payload |
|---|---|
| `OrderCreated` | `{ type, order_id, user_id, items }` |
| `InventoryReserved` | `{ type, order_id, items }` |
| `PaymentSuccessful` | `{ type, order_id, payment_info }` |

---

## Proto Contracts

All protobuf definitions live in `backend/proto/src/ecommerce/`:

```
ecommerce/
├── products/v1/products.proto
├── users/v1/users.proto
├── order/v1/order.proto
├── inventory/v1/inventory.proto
├── payment/v1/payment.proto
└── checkout/v1/checkout.proto
```

Regenerate after editing:

```bash
cd backend/proto
make gen-all
```

---

## Database Schemas

All services share the `ecom-db` PostgreSQL database with isolated schemas:

| Schema | Service | Key Tables |
|---|---|---|
| `products` | product-service | categories, brands, products, product_variants, product_images, product_reviews, price_rules |
| `users` | user-service | users |
| `orders` | order-service | orders, order_items |
| `inventory` | inventory-service | inventory |

---

## Tech Stack

| Layer | Technology |
|---|---|
| Frontend | Next.js 15, TypeScript, Tailwind CSS, Zustand |
| API Gateway | FastAPI (Python) |
| gRPC services | Python, grpcio, asyncpg, SQLAlchemy |
| Service discovery | Apache Zookeeper (kazoo) |
| Event streaming | Apache Kafka (KRaft), confluent-kafka |
| Read model | MongoDB (motor) |
| Databases | PostgreSQL 16 |
| Proto generation | buf CLI |
| Python packaging | uv |
| Containerisation | Docker, Docker Compose |

---

## Sprint History

| Sprint | Status | Description |
|---|---|---|
| Sprint 1 | ✅ Complete | Order placement E2E — proto contracts, 4 new gRPC services, checkout saga, CQRS worker, frontend |

---

## Roadmap

- [ ] Auth/JWT middleware on gateway
- [ ] Order history page (reads from MongoDB read model)
- [ ] Real inventory seeding with product variant IDs
- [ ] Integration smoke tests
- [ ] Payment service — real provider integration

---

## Built with GitHub Copilot

This project was built end-to-end using the **GitHub Copilot CLI** and its AI team orchestration skill. No code was written by hand.

### Tools & Skills Used

#### [`@ai-team-producer`](https://github.com/features/copilot) — Remy (Sprint Producer)

Used to plan Sprint 1 before any code was written.

```
@ai-team-producer Create sprint 1 plan. Scope: order feature — cart → POST /api/orders
→ gateway → checkout-service (gRPC orchestrator) → Kafka. CQRS for read/write.
Run a team consilium to validate the plan.
```

Remy produced:
- `docs/sprint-1/plan.md` — 11 tasks across 6 phases with proto contracts and Kafka event schema
- `docs/sprint-1/progress.md` — live progress tracker
- `docs/sprint-1/consilium.md` — cross-agent review (Sage, Nova, Ivy) with findings adopted into the plan:
  - Compensating `ReleaseInventory` transaction on payment failure
  - `SELECT FOR UPDATE` on inventory rows to prevent race conditions
  - User picker dropdown in checkout (no auth yet)
  - CORS middleware on the gateway

#### [`@ai-team-dev`](https://github.com/features/copilot) — Nova + Sage (Dev Team)

Used to execute Sprint 1 in full after the plan was validated.

```
@ai-team-dev Read PROJECT_BRIEF.md, then docs/sprint-1/plan.md. Execute Sprint 1.
```

Nova (frontend) and Sage (backend) delivered:
- 7 git commits, 101 files, ~10 500 lines added
- Protobuf contracts for `order`, `inventory`, `payment`, `checkout`
- 4 new gRPC services (`order-service`, `inventory-service`, `payment-service`, `checkout-service`)
- Gateway integration (`POST /api/orders`)
- CQRS Kafka worker → MongoDB
- Full Next.js frontend (product listing, cart, checkout, order success)

#### GitHub Copilot CLI (main chat)

Used for all infrastructure, configuration, and documentation tasks:

| Task | What Copilot did |
|---|---|
| **Docker Compose** | Rewrote `docker-compose.yml` — all 17 services, Kafka dual-listener config, `db-init` one-shot container, `depends_on` chains |
| **Environment wiring** | Added `ZOOKEEPER_HOST`, `SERVICE_HOST`, `KAFKA_BOOTSTRAP_SERVERS` env vars to all 7 service `main.py` files |
| **Dockerfiles** | Created `Dockerfile` for gateway, workers, and frontend |
| **DB init script** | Created `backend/db-init/init.sh` — creates all 4 PostgreSQL schemas and runs table SQL in correct schema context |
| **README** | Wrote this file |

### How it works

The Copilot CLI acts as the **message bus** between specialised AI agents that run in parallel subprocesses:

```
GitHub Copilot CLI
        │
        ├── @ai-team-producer  →  sprint plans, consilium, issue triage
        │
        ├── @ai-team-dev       →  feature branches, implementation, commits
        │
        └── @ai-team-qa        →  playtesting, bug reports, sign-off docs
```

Each agent reads `PROJECT_BRIEF.md` and the relevant sprint docs to maintain context across sessions.
