# E-Commerce Platform — Project Brief

## 1. Project Overview
Microservices-based e-commerce platform with gRPC services, Kafka event streaming, CQRS pattern, and a Next.js frontend.

## 2. Architecture

### Services
| Service | Port | Tech | Description |
|---------|------|------|-------------|
| gateway | 8000 | FastAPI | API gateway — routes HTTP to gRPC via Zookeeper discovery |
| product-service | 50051 | gRPC + PostgreSQL | Product/Brand CRUD, publishes to Kafka |
| user-service | 50052 | gRPC + PostgreSQL | User listing and detail |
| order-service | 50053 | gRPC + PostgreSQL | Order write side (CreateOrder, GetOrder) |
| inventory-service | 50054 | gRPC + PostgreSQL | Inventory reservation/release |
| payment-service | 50055 | gRPC (mock) | Payment processing (mock) |
| checkout-service | 50056 | gRPC + Kafka | Orchestrator — PlaceOrder saga |
| workers | — | confluent-kafka + MongoDB | CQRS read-model consumer |

### Infrastructure
- PostgreSQL on `localhost:5433` (user: postgres, pass: postgres, db: ecom-db)
- Kafka on `localhost:9092` (KRaft mode)
- Zookeeper on `localhost:2181`
- MongoDB on `localhost:27017`

### Key Patterns
- Service discovery via Zookeeper (`/services/{service-name}/instance-*`)
- gRPC for inter-service communication
- Kafka for async event streaming (`order-events-topic`)
- CQRS: write side = PostgreSQL, read side = MongoDB
- `uv` for Python dependency management
- `buf` for proto code generation

## 3. Frontend
- Next.js 14 (App Router) + TypeScript + Tailwind CSS
- Zustand for cart state management
- Product listing → Cart → Checkout → Order Success flow

## 4. Proto Package
- Location: `backend/proto/`
- Generated to: `backend/proto/src/gen/ecommerce/`
- Build: `cd backend/proto && make gen-all`

## 5. Repository Structure
```
backend/
  gateway/          # FastAPI API gateway
  product-service/  # gRPC, PostgreSQL
  user-service/     # gRPC, PostgreSQL
  order-service/    # gRPC, PostgreSQL (orders schema)
  inventory-service/# gRPC, PostgreSQL (inventory schema)
  payment-service/  # gRPC, mock only
  checkout-service/ # gRPC orchestrator + Kafka producer
  workers/          # Kafka consumer + MongoDB CQRS
  proto/            # Shared protobuf contracts (own git repo)
frontend/           # Next.js app
docs/               # Sprint plans and progress
```

## 6. Kafka Events (topic: order-events-topic)
- `OrderCreated`: `{type, order_id, user_id, items}`
- `InventoryReserved`: `{type, order_id, items}`
- `PaymentSuccessful`: `{type, order_id, payment_info}`

## 7. Sprint History

### Sprint 1 — Order Placement E2E (COMPLETED)
- Proto contracts: order, inventory, payment, checkout
- order-service (port 50053), inventory-service (50054), payment-service (50055)
- checkout-service orchestrator (port 50056) with compensating transactions
- Gateway: POST /api/orders + CORS middleware
- CQRS worker: confluent_kafka consumer → MongoDB
- Frontend: product listing, cart (Zustand), checkout, order success

## 8. Outstanding Issues / Next Sprint
- Integration smoke tests (requires all services + MongoDB running)
- Docker Compose updates for new services (order/inventory/payment/checkout) + MongoDB
- Auth/JWT middleware on gateway
- Order history page fetching from MongoDB read model (`GET /api/orders/{user_id}`)
- Real product variant pricing surfaced in checkout
- `inventory-service` seed.sql: replace dummy UUIDs with real product IDs