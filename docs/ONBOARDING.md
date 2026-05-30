# Onboarding Guide — `ecomm`

> _Generated from the project's knowledge graph. Last updated: 2026-05-30._

---

## Table of Contents

1. [Project Overview](#project-overview)
2. [Architecture Layers](#architecture-layers)
3. [Key Concepts](#key-concepts)
4. [Guided Tour](#guided-tour)
5. [File Map](#file-map)
6. [Complexity Hotspots](#complexity-hotspots)

---

## 1. Project Overview

**ecomm** is a microservices-based e-commerce backend built for learning and experimentation. All inter-service communication goes through gRPC contracts defined in Protocol Buffers; external HTTP clients talk to a single FastAPI gateway that acts as the system's front door.

| Dimension   | Details |
|-------------|---------|
| **Languages** | Python, Protobuf, SQL, YAML, Dockerfile, Makefile, Shell, TOML |
| **Frameworks** | FastAPI, gRPC, Protocol Buffers, Apache Kafka, SQLAlchemy (async), ZooKeeper / Kazoo, Docker Compose |
| **Databases** | PostgreSQL (relational write store), MongoDB (CQRS read model) |
| **Messaging** | Apache Kafka + ZooKeeper (KRaft mode) |

### High-Level Flow

```
HTTP Client
    │
    ▼
[API Gateway]  (FastAPI · ZooKeeper service discovery)
    │  gRPC
    ├──────────► [Product Service]  (PostgreSQL · Kafka producer)
    │                    │ Kafka event
    │                    ▼
    │           [Order Workers]  (MongoDB read projections)
    │
    └──────────► [User Service]    (PostgreSQL)
```

---

## 2. Architecture Layers

### Layer 1 · Infrastructure

Docker Compose orchestration defining every backing service needed to run locally.

**Services**: PostgreSQL (`ecom-db`, port 5432), pgAdmin (port 5050), ZooKeeper (port 2181), Kafka (port 9092), Kafka UI (port 8080), MongoDB (port 27017), Mongo Express (port 8081).

Key file: `docker-compose.yml`

---

### Layer 2 · API Gateway

FastAPI HTTP entry point. Handles all client requests, discovers live gRPC service addresses via ZooKeeper, and proxies calls to downstream microservices.

Key files:
- `backend/gateway/main.py` — app wiring, lifespan ZooKeeper watcher
- `backend/gateway/grpc_clients.py` — channel lifecycle, error mapping
- `backend/gateway/dependencies.py` — FastAPI `Depends()` stub injection
- `backend/gateway/routers/brands.py` — GET `/brands`, GET `/brands/{id}`
- `backend/gateway/routers/products.py` — GET/POST `/products`
- `backend/gateway/routers/users.py` — GET `/users`, `/users/{id}`

---

### Layer 3 · Product Service

gRPC microservice managing the full product catalog (brands, categories, products, variants, images, pricing). Backed by PostgreSQL via async SQLAlchemy. Publishes Kafka events on mutations.

Key files:
- `backend/product-service/main.py` — server entry point, ZooKeeper leader election
- `backend/product-service/src/registry.py` — gRPC servicer registration
- `backend/product-service/src/core/products/service.py` — all CRUD RPCs + Kafka publish
- `backend/product-service/src/core/brands/service.py` — read-only brand RPCs
- `backend/product-service/src/core/products/model.py` — rich ORM domain model
- `backend/product-service/src/db.py` — async engine + session factory
- `backend/product-service/table.sql` — PostgreSQL DDL (7 tables)
- `backend/product-service/seed.sql` — initial seed data

---

### Layer 4 · User Service

gRPC microservice managing user accounts, addresses, email verification, password resets, sessions, and notification preferences. Backed by PostgreSQL.

Key files:
- `backend/user-service/main.py` — server entry point, ZooKeeper registration
- `backend/user-service/src/registry.py` — gRPC servicer registration
- `backend/user-service/src/core/users/service.py` — GetUserDetail / GetUserList RPCs
- `backend/user-service/src/core/users/models.py` — ORM models for 6 tables
- `backend/user-service/src/db.py` — async engine + session factory
- `backend/user-service/table.sql` — PostgreSQL DDL (6 tables)

---

### Layer 5 · Event Workers

Kafka consumer services for asynchronous event processing and CQRS read-model projection.

Key files:
- `backend/workers/order.py` — Kafka consumer → MongoDB upsert (CQRS read side)
- `backend/workers/main.py` — scaffold entry point (work in progress)
- `backend/order-service/main.py` — scaffold for full order service (work in progress)

---

### Layer 6 · Proto / Shared Schema

Source of truth for all gRPC service contracts. `.proto` files are compiled to Python stubs via `buf` + `protoc-gen-python`.

Key files:
- `backend/proto/src/ecommerce/products/v1/product.proto` — ProductService (5 CRUD RPCs)
- `backend/proto/src/ecommerce/users/v1/user.proto` — UserService (2 read RPCs)
- `backend/proto/src/ecommerce/brand/v1/brand.proto` — BrandService (2 read RPCs)
- `backend/proto/src/ecommerce/common/v1/common.proto` — shared `Meta` pagination type
- `backend/proto/buf.gen.yaml` — code-generation pipeline config
- `backend/proto/Makefile` — `make gen-all` to regenerate stubs

Generated stubs live under `backend/proto/src/gen/` — **never edit these by hand**.

---

### Layer 7 · Placeholder Services

Stub microservices (checkout, inventory, payment) reserved for future implementation. Each contains only a bare `Dockerfile`.

---

## 3. Key Concepts

### gRPC + Protobuf Contracts
All inter-service communication uses strongly typed Protobuf messages over gRPC. The `.proto` files are the canonical API — both the gateway (client side) and each microservice (server side) derive their code from them. Edit `.proto` files, then run `make gen-all` in `backend/proto/` to regenerate Python stubs.

### ZooKeeper Service Discovery
There is no hard-coded address for any gRPC service. On startup, each service registers its address in ZooKeeper. The gateway's `main.py` opens a `watch_instance_changes` watcher at startup so it always holds the current live address for every downstream service.

### CQRS Pattern (Command-Query Responsibility Segregation)
Writes go to **PostgreSQL** (via the product/user services). On a `CreateProduct` call, `products/service.py` publishes a Kafka event. The `backend/workers/order.py` Kafka consumer projects that event into **MongoDB** as a denormalized read model — enabling fast reads without hitting the transactional database.

### Async SQLAlchemy
Both `product-service` and `user-service` use `asyncpg` + `SQLAlchemy` with async sessions. The `get_db` dependency in each service's `db.py` yields an `AsyncSession` per gRPC handler call.

### Multi-Stage Dockerfiles
The product-service and user-service Dockerfiles use multi-stage builds (`base` → `dev` with file-watchers → production). The `dev` stage supports hot-reload during local development.

---

## 4. Guided Tour

Follow these 10 steps in order to build a complete mental model of the codebase.

### Step 1 · Infrastructure Stack
**Start here:** `docker-compose.yml`

Read this file first. It shows every moving part — PostgreSQL, Kafka + ZooKeeper, MongoDB — in one place. Understanding which backing services exist and which ports they expose gives you the context needed to follow every other layer.

---

### Step 2 · API Gateway Entry Point
**Files:** `backend/gateway/main.py`, `backend/gateway/grpc_clients.py`

The FastAPI app wires routers for brands, products, and users. Its lifespan context manager calls `watch_instance_changes` to discover live gRPC service addresses via ZooKeeper. `grpc_clients.py` owns the gRPC channel lifecycle and maps gRPC error codes to HTTP exceptions.

---

### Step 3 · Gateway Routing Layer
**Files:** `backend/gateway/dependencies.py`, `backend/gateway/routers/products.py`, `backend/gateway/routers/users.py`

`dependencies.py` uses FastAPI's `Depends()` system to inject the correct gRPC stub into each route handler. The router files are thin HTTP facades — they translate an HTTP request into a gRPC call and return the result.

---

### Step 4 · Protobuf Service Contracts
**Files:** `product.proto`, `user.proto`, `brand.proto`, `common.proto`

Read the `.proto` files **before** looking at any service implementation. They are the canonical contracts both the gateway and each microservice agree on. `product.proto` defines 5 CRUD RPCs and a `ProductStatus` enum. `common.proto` provides the shared `Meta` pagination type.

---

### Step 5 · Generated Stubs & Toolchain
**Files:** `backend/proto/Makefile`, `backend/proto/buf.gen.yaml`, `product_pb2_grpc.py`

`make gen-all` runs `buf generate` which invokes `protoc-gen-python` and `protoc-gen-pyi`, writing output to `src/gen/`. Each generated `*_pb2_grpc.py` contains: a **client Stub** (used by the gateway), an **abstract Servicer** base class (implemented by the service), a server registration helper, and `.pyi` type stubs. Never edit generated files by hand.

---

### Step 6 · gRPC Service Bootstrapping
**Files:** `backend/product-service/main.py`, `backend/product-service/src/registry.py`, `backend/user-service/main.py`

These entry points mirror the gateway. Instead of consuming stubs they register servicers. On startup: distributed-lock leader election via ZooKeeper → register service address → bind servicer implementations to the gRPC server via `registry.py`.

---

### Step 7 · Business Logic & Kafka Events
**Files:** `backend/product-service/src/core/products/service.py`, `backend/product-service/src/core/brands/service.py`

`products/service.py` implements every RPC from `product.proto`: async SQLAlchemy queries, ORM → protobuf mapping, and — critically — a Kafka event published after `CreateProduct`. This is the CQRS write side.

---

### Step 8 · ORM Models & DB Session
**Files:** `backend/product-service/src/core/products/model.py`, `backend/user-service/src/core/users/models.py`, `backend/product-service/src/db.py`

`products/model.py` is the richest file in the codebase: `Category` uses a PostgreSQL `LTREE` column for hierarchy, `Product` links to `Category` and `Brand`, and `ProductVariant`, `ProductImage`, `ProductReview`, `PriceRule` hang off it as one-to-many relationships. `db.py` wires the async engine and session factory.

---

### Step 9 · PostgreSQL Schema
**Files:** `backend/product-service/table.sql`, `backend/user-service/table.sql`

The SQL DDL files show the exact shape of the data. Product schema: 7 tables with composite indexes. User schema: 6 tables covering the full identity lifecycle (users, addresses, email verification, password resets, sessions, notification preferences). Read alongside the ORM models to map columns to Python attributes.

---

### Step 10 · CQRS Event Workers
**Files:** `backend/workers/order.py`, `backend/workers/main.py`, `backend/order-service/main.py`

`workers/order.py` is the CQRS read side: a Kafka consumer that reads from `order-events-topic` and upserts MongoDB projection documents for `OrderCreated`, `InventoryReserved`, and `PaymentSuccessful` events. This denormalized MongoDB view enables fast reads without touching the PostgreSQL write database.

---

## 5. File Map

### Infrastructure

| File | Purpose |
|------|---------|
| `docker-compose.yml` | Full local dev environment — all 8 backing services |

### API Gateway (`backend/gateway/`)

| File | Purpose |
|------|---------|
| `main.py` | FastAPI app entry point, ZooKeeper watcher, router registration |
| `grpc_clients.py` | gRPC channel lifecycle, error-code mapping |
| `dependencies.py` | FastAPI `Depends()` providers for gRPC stubs |
| `routers/brands.py` | GET `/brands`, GET `/brands/{id}` |
| `routers/products.py` | GET `/products`, GET `/products/{id}`, POST `/products` |
| `routers/users.py` | GET `/users`, GET `/users/{id}`, GET `/users/{id}/products` |
| `pyproject.toml` | Gateway dependencies (FastAPI, grpcio, kazoo, …) |

### Product Service (`backend/product-service/`)

| File | Purpose |
|------|---------|
| `main.py` | gRPC server entry point + ZooKeeper leader election |
| `src/registry.py` | Binds servicers to the gRPC server |
| `src/core/products/service.py` | All product CRUD RPCs + Kafka event publish |
| `src/core/brands/service.py` | Read-only brand RPCs |
| `src/core/products/model.py` | ORM: Category (LTREE), Product, Variant, Image, Review, PriceRule |
| `src/core/brands/model.py` | ORM: Brand |
| `src/db.py` | Async SQLAlchemy engine + session factory |
| `table.sql` | PostgreSQL DDL — 7 tables |
| `seed.sql` | Initial seed data |
| `Dockerfile` | Multi-stage Docker image (base / dev / prod) |

### User Service (`backend/user-service/`)

| File | Purpose |
|------|---------|
| `main.py` | gRPC server entry point + ZooKeeper registration |
| `src/registry.py` | Binds UserService servicer to the gRPC server |
| `src/core/users/service.py` | GetUserDetail / GetUserList RPCs |
| `src/core/users/models.py` | ORM: User, UserAddress, EmailVerification, PasswordReset, Session, NotificationPrefs |
| `src/db.py` | Async SQLAlchemy engine + session factory |
| `table.sql` | PostgreSQL DDL — 6 tables |
| `Dockerfile` | Multi-stage Docker image |

### Proto / Shared Schema (`backend/proto/`)

| File | Purpose |
|------|---------|
| `src/ecommerce/products/v1/product.proto` | ProductService contract (5 RPCs, ProductStatus enum) |
| `src/ecommerce/users/v1/user.proto` | UserService contract (2 RPCs) |
| `src/ecommerce/brand/v1/brand.proto` | BrandService contract (2 RPCs) |
| `src/ecommerce/common/v1/common.proto` | Shared `Meta` pagination type |
| `Makefile` | `make gen-all` → runs buf generate |
| `buf.gen.yaml` | buf plugin config (protoc-gen-python, protoc-gen-pyi) |
| `src/gen/` | **Auto-generated** — do not edit manually |

### Event Workers (`backend/workers/`)

| File | Purpose |
|------|---------|
| `order.py` | Kafka consumer → MongoDB CQRS read-model projections |
| `main.py` | Scaffold entry point (work in progress) |

### Placeholder Services

| Service | Status |
|---------|--------|
| `backend/checkout-service/` | Stub — Dockerfile only |
| `backend/inventory-service/` | Stub — Dockerfile only |
| `backend/payment-service/` | Stub — Dockerfile only |
| `backend/order-service/` | Early scaffold — Kafka consumer framework |

---

## 6. Complexity Hotspots

These files are the most complex in the codebase. New developers should approach them carefully and read the relevant Protobuf contracts and SQL schema alongside them.

| File | Complexity | Why It's Complex |
|------|-----------|-----------------|
| `backend/product-service/src/core/products/model.py` | **complex** | Six interrelated ORM models; `Category` uses PostgreSQL `LTREE`; many relationships (variants, images, reviews, pricing) |
| `backend/product-service/src/core/products/service.py` | **complex** | Implements 5 gRPC RPCs; async SQLAlchemy queries; ORM → protobuf mapping; Kafka event publishing |
| `backend/user-service/src/core/users/models.py` | **complex** | Six ORM models covering the full identity lifecycle with security-sensitive fields |
| `backend/product-service/table.sql` | **complex** | 7 PostgreSQL tables with composite indexes, LTREE extension, JSONB columns |
| `backend/user-service/table.sql` | **complex** | 6 PostgreSQL tables with security-sensitive token/session management |
| `backend/product-service/seed.sql` | **complex** | Large multi-table seed script; requires understanding of all 7 product tables |
| `docker-compose.yml` | **complex** | Coordinates 8 services with health checks, dependencies, volume mounts, and environment wiring |
| `backend/proto/src/gen/.../product_pb2_grpc.py` | **complex** | Auto-generated; contains client stub, abstract servicer, registration helper — understand the pattern, don't read line-by-line |
| `backend/proto/src/gen/.../user_pb2_grpc.py` | **complex** | Same pattern as above for UserService |

> **Tip:** The generated `*_pb2_grpc.py` files look intimidating but follow a fixed pattern. Once you understand the pattern from one file (e.g., `product_pb2_grpc.py`) you understand all of them.

---

## Getting Started Checklist

```bash
# 1. Start all infrastructure services
docker compose up -d

# 2. Generate protobuf stubs (if not already generated)
cd backend/proto && make gen-all

# 3. Run the product service
cd backend/product-service && make run_server

# 4. Run the user service
cd backend/user-service && make run_server

# 5. Run the API gateway
cd backend/gateway && make run_server

# 6. Explore the API
curl http://localhost:8000/brands
curl http://localhost:8000/products
```

Infrastructure UIs:
- **pgAdmin**: http://localhost:5050
- **Kafka UI**: http://localhost:8080
- **Mongo Express**: http://localhost:8081
