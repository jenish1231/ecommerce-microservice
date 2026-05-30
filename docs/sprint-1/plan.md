# Sprint 1 — Order Feature

> **Sprint Goal:** Build end-to-end order placement — user adds items to cart, places order via gateway → checkout-service orchestrates gRPC calls to order/inventory/payment services → publishes Kafka event → CQRS worker updates MongoDB read model.
> **Branch:** `feature/sprint-1`
> **Estimated effort:** 3–4 days

---

## Prioritized Task List

| #  | Task                                           | Owner | Est  | Description |
|----|------------------------------------------------|-------|------|-------------|
| 1  | Define proto contracts                         | Sage  | 2h   | Add `order.proto`, `inventory.proto`, `payment.proto`, `checkout.proto` to `backend/proto/src/ecommerce/`. Regenerate Python stubs with `buf generate`. |
| 2  | Implement order-service (write side)           | Sage  | 3h   | Full gRPC service: `CreateOrder`, `GetOrder`. SQLAlchemy models + migrations. Register with Zookeeper on port 50053. |
| 3  | Implement inventory-service                    | Sage  | 2h   | gRPC service: `ReserveInventory`, `ReleaseInventory`. Seed with product stock data. Register with Zookeeper on port 50054. |
| 4  | Implement payment-service                      | Sage  | 2h   | gRPC service: `ProcessPayment`. Stubbed/mock implementation (no real gateway). Register with Zookeeper on port 50055. |
| 5  | Implement checkout-service (orchestrator)      | Sage  | 4h   | gRPC service: `PlaceOrder`. Calls order-service → inventory-service → payment-service in sequence. Publishes `OrderCreated`, `InventoryReserved`, `PaymentSuccessful` events to Kafka `order-events-topic`. Register with Zookeeper on port 50056. |
| 6  | Gateway: add `POST /api/orders` router         | Sage  | 1h   | Add `backend/gateway/routers/orders.py`. Open gRPC channel to checkout-service via Zookeeper discovery. Wire `CheckoutStub` in `grpc_clients.py` and `dependencies.py`. |
| 7  | Complete CQRS workers                          | Sage  | 2h   | Finish `backend/workers/order.py` — add proper Kafka consumer setup (confluent_kafka), handle all 3 event types, wire into `workers/main.py`. Add MongoDB connection handling. |
| 8  | Frontend: Cart state & product listing         | Nova  | 3h   | Set up Next.js/React in `frontend/`. Product listing page fetches `GET /products`. Cart state managed with Zustand or React Context. Add/remove items, quantity controls. |
| 9  | Frontend: Place Order flow                     | Nova  | 2h   | Checkout page with cart summary. `POST /api/orders` call with cart payload. Loading state, success/error feedback. |
| 10 | Frontend: Order confirmation / read model      | Nova  | 1h   | After order placed, fetch order status from read model (GET endpoint to be added in Sprint 2). For now, display success screen with order ID. |
| 11 | Integration smoke test                         | Ivy   | 2h   | Manual end-to-end: place order via frontend → verify DB write → verify Kafka event → verify MongoDB read model updated. Document in `docs/sprint-1/done.md`. |

---

## Work Schedule

### Phase 1: Proto & Data Contracts (Task 1)
- Add `order.proto`, `inventory.proto`, `payment.proto`, `checkout.proto` to `backend/proto/src/ecommerce/`
- Run `buf generate` from `backend/proto/`
- Commit generated stubs to proto repo (`backend/proto` is its own git repo — commit there first, then update `pyproject.toml` references in affected services)
- **Checkpoint commit:** `sprint-1: add order/inventory/payment/checkout proto contracts`

### Phase 2: gRPC Services — order, inventory, payment (Tasks 2–4)
- Follow existing pattern: `main.py` → Zookeeper register → gRPC serve; `src/registry.py` → wire servicers; `src/core/{domain}/service.py` + `model.py`; `src/db.py`
- order-service: PostgreSQL schema in `table.sql`, models with SQLAlchemy async, `CreateOrder` persists to `orders` table, `GetOrder` queries
- inventory-service: PostgreSQL `inventory` table (product_id, quantity_available, quantity_reserved), `ReserveInventory` checks stock and reserves atomically
- payment-service: mock implementation — always returns success (real gateway out of scope)
- **Checkpoint commit:** `sprint-1: implement order, inventory, payment gRPC services`

### Phase 3: checkout-service Orchestrator (Task 5)
- checkout-service has NO database of its own — it only orchestrates
- `PlaceOrder` RPC flow:
  1. Call `order-service.CreateOrder` → get `order_id`
  2. Call `inventory-service.ReserveInventory` → reserve items
  3. Call `payment-service.ProcessPayment` → charge user
  4. Produce Kafka events: `OrderCreated`, `InventoryReserved`, `PaymentSuccessful` to `order-events-topic`
  5. Return `PlaceOrderResponse(order_id=..., status="CONFIRMED")`
- Error handling: if inventory reservation fails → do NOT call payment, return gRPC error `FAILED_PRECONDITION`
- **Checkpoint commit:** `sprint-1: implement checkout-service orchestrator`

### Phase 4: Gateway Integration (Task 6)
- Add `backend/gateway/routers/orders.py`:
  ```
  POST /api/orders  →  CheckoutStub.PlaceOrder(PlaceOrderRequest)
  ```
- Update `grpc_clients.py`: open channel to checkout-service via Zookeeper discovery (same pattern as product/user)
- Update `dependencies.py`: add `CheckoutStub`
- Update `main.py`: include `orders` router
- **Checkpoint commit:** `sprint-1: gateway POST /api/orders → checkout-service`

### Phase 5: CQRS Workers (Task 7)
- Replace stub `KafkaConsumer` import in `workers/order.py` with `confluent_kafka.Consumer`
- Add proper consumer config (group_id, auto_offset_reset, bootstrap_servers)
- Handle `OrderCreated`, `InventoryReserved`, `PaymentSuccessful` events
- Wire into `workers/main.py` so it runs on startup
- Add MongoDB connection via `pymongo.MongoClient` (env var `MONGODB_URL`)
- **Checkpoint commit:** `sprint-1: complete CQRS Kafka→MongoDB worker`

### Phase 6: Frontend Cart & Order UI (Tasks 8–10)
- Bootstrap frontend: `cd frontend && npx create-next-app@latest . --typescript --tailwind --app`
- Products page: fetch `GET /products` from gateway, display product cards with "Add to Cart"
- Cart: Zustand store — `{ items: [{product_id, name, quantity, price}], addItem, removeItem, clearCart }`
- Checkout page: cart summary + "Place Order" button → `POST /api/orders` with `{ user_id, items: [{product_id, quantity}] }`
- Order success page: display `order_id`
- **Checkpoint commit:** `sprint-1: frontend cart and order placement UI`

---

## Success Criteria

- [ ] `POST /api/orders` returns `200` with `order_id` when inventory is available
- [ ] Order record exists in PostgreSQL `orders` table after placement
- [ ] Kafka topic `order-events-topic` receives `OrderCreated` + `InventoryReserved` + `PaymentSuccessful` events
- [ ] MongoDB `ecommerce_read_db.orders_view` document is created/updated by the worker
- [ ] `POST /api/orders` returns `412 FAILED_PRECONDITION` when inventory is unavailable
- [ ] Frontend can add items to cart and submit an order end-to-end
- [ ] All services register with Zookeeper and gateway discovers them at startup
- [ ] No hardcoded service addresses in gateway (all via Zookeeper)

---

## What's NOT in This Sprint

| Feature | Reason |
|---------|--------|
| Authentication / JWT | Deferred — Sprint 2; `user_id` will be passed in request body for now |
| Real payment gateway (Stripe etc.) | Deferred — payment-service is mocked |
| Order cancellation / refund flow | Deferred — Sprint 2 |
| `GET /api/orders/:id` read endpoint | Deferred — Sprint 2 (MongoDB read model query) |
| Saga / compensating transactions | Deferred — checkout-service uses simple sequential orchestration; full saga with rollback is Sprint 3+ |
| Frontend authentication | Deferred — user_id hardcoded/inputted for Sprint 1 |
| Inventory seeding UI | Out of scope — seed via SQL script |
| Docker Compose for new services | Deferred — services run with `uv run` locally in Sprint 1 |

---

## Proto Contract Reference

### `checkout.proto`
```proto
service CheckoutService {
  rpc PlaceOrder(PlaceOrderRequest) returns (PlaceOrderResponse);
}
message PlaceOrderRequest {
  string user_id = 1;
  repeated OrderItem items = 2;
}
message OrderItem {
  string product_id = 1;
  int32 quantity = 2;
  double unit_price = 3;
}
message PlaceOrderResponse {
  string order_id = 1;
  string status = 2;
}
```

### `order.proto`
```proto
service OrderService {
  rpc CreateOrder(CreateOrderRequest) returns (CreateOrderResponse);
  rpc GetOrder(GetOrderRequest) returns (GetOrderResponse);
}
```

### `inventory.proto`
```proto
service InventoryService {
  rpc ReserveInventory(ReserveInventoryRequest) returns (ReserveInventoryResponse);
  rpc ReleaseInventory(ReleaseInventoryRequest) returns (ReleaseInventoryResponse);
}
```

### `payment.proto`
```proto
service PaymentService {
  rpc ProcessPayment(ProcessPaymentRequest) returns (ProcessPaymentResponse);
}
```

---

## Kafka Event Schema

All events published to topic `order-events-topic`:

```json
// OrderCreated
{ "type": "OrderCreated", "order_id": "...", "user_id": "...", "items": [...] }

// InventoryReserved
{ "type": "InventoryReserved", "order_id": "...", "items": [{"product_id": "...", "quantity": 2}] }

// PaymentSuccessful
{ "type": "PaymentSuccessful", "order_id": "...", "payment_info": {"amount": 99.99, "currency": "USD"} }
```

---

## Agent Prompt (for dev team execution)

> Read `docs/sprint-1/plan.md`. Execute Sprint 1.
>
> First: `git checkout -b feature/sprint-1`
>
> Follow the phase order strictly — proto first, then services, then checkout orchestrator, then gateway, then workers, then frontend.
> Make a checkpoint commit after each phase.
> Update `docs/sprint-1/progress.md` after each phase completes.
> When done: push branch and create PR.
>
> **Proto note:** `backend/proto` is its own git repo. After editing protos and regenerating stubs, commit inside `backend/proto/` separately before committing to the main repo.
