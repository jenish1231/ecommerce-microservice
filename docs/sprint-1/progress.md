# Sprint 1 — Progress Tracker

> If context overflows, start a new chat:
> "Read `docs/sprint-1/plan.md` and `docs/sprint-1/progress.md`. Continue from where it left off."

## Task Status

| #  | Task                                      | Status           | Notes |
|----|-------------------------------------------|------------------|-------|
| 1  | Define proto contracts                    | ✅ Done          | order, inventory, payment, checkout protos + gen |
| 2  | Implement order-service (write side)      | ✅ Done          | Port 50053, PostgreSQL orders schema |
| 3  | Implement inventory-service               | ✅ Done          | Port 50054, SELECT FOR UPDATE pattern |
| 4  | Implement payment-service                 | ✅ Done          | Port 50055, mock — always succeeds |
| 5  | Implement checkout-service (orchestrator) | ✅ Done          | Port 50056, Zookeeper discovery, Kafka producer |
| 6  | Gateway: add POST /api/orders router      | ✅ Done          | CORS, checkout stub, orders router |
| 7  | Complete CQRS workers                     | ✅ Done          | confluent_kafka Consumer, proper poll loop, MongoDB upserts |
| 8  | Frontend: Cart state & product listing    | ✅ Done          | Next.js 15, Zustand cart, ProductCard, CartItem |
| 9  | Frontend: Place Order flow                | ✅ Done          | Checkout page, user picker, POST /api/orders |
| 10 | Frontend: Order confirmation screen       | ✅ Done          | order-success page with order_id display |
| 11 | Integration smoke test                    | ⏭️ Deferred      | Pre-conditions: all services + MongoDB running |

## Phase Status

| Phase | Name                        | Status         |
|-------|-----------------------------|----------------|
| 1     | Proto & Data Contracts      | ✅ Done        |
| 2     | gRPC Services               | ✅ Done        |
| 3     | checkout-service Orchestrator | ✅ Done        |
| 4     | Gateway Integration         | ✅ Done        |
| 5     | CQRS Workers                | ✅ Done        |
| 6     | Frontend Cart & Order UI    | ✅ Done        |

## Bugs Found

| # | Description | Severity | Status | Fix |
|---|-------------|----------|--------|-----|

## Notes

[Free-form notes about decisions, issues, or context for recovery]
