# Sprint 1 — Team Consilium

> Date: 2026-05-30
> Sprint: Sprint 1 — Order Feature
> Facilitator: Remy (Producer)

Each team member reviewed the Sprint 1 plan from their perspective. Concerns flagged and Remy's rulings follow.

---

## Sage (Backend Engineer)

**Concern 1 — Proto repo is a separate git repo (cross-repo dependency)**
> `backend/proto` has its own `.git`. Every new service in this sprint (order, inventory, payment, checkout) requires new `.proto` files and regenerated stubs. This creates a sequencing risk: if proto stubs aren't committed and the consuming services pull from a stale version, gRPC calls will fail silently at runtime.
>
> **Recommendation:** Task 1 (proto) must be fully committed and stubs propagated to all service `pyproject.toml` dependencies before any service coding begins. Add an explicit gate: "do not start Task 2 until `buf generate` passes and proto package is importable in a clean venv."

**Concern 2 — Inventory reservation must be atomic**
> `ReserveInventory` reads `quantity_available` then decrements it. Under concurrent orders for the same product, this is a classic TOCTOU race. PostgreSQL row-level locking (`SELECT ... FOR UPDATE`) must be used inside the reservation transaction.
>
> **Recommendation:** Explicitly call out `SELECT FOR UPDATE` in the inventory-service implementation note.

**Concern 3 — checkout-service failure modes need explicit handling**
> The plan says "if inventory reservation fails → return FAILED_PRECONDITION." But what if payment fails after inventory is already reserved? The inventory reservation must be released. Without a compensating call, we leak reserved stock.
>
> **Recommendation:** Add to Phase 3: if `ProcessPayment` fails → call `inventory-service.ReleaseInventory` before returning error to client. This is a minimal compensation step (not a full saga).

---

## Nova (Frontend Engineer)

**Concern 1 — Frontend is completely empty, bootstrapping takes time**
> The `frontend/` directory has no files. `create-next-app` bootstrapping, Tailwind setup, and establishing the API client layer (base URL, error handling) is non-trivial work that the estimate of 3h for Task 8 may undercount.
>
> **Recommendation:** Split Task 8 into two sub-tasks — (8a) Bootstrap Next.js + API client layer (1h), (8b) Product listing + cart UI (2h). This makes blockers visible earlier.

**Concern 2 — `user_id` must come from somewhere**
> The plan defers auth to Sprint 2 but `POST /api/orders` requires a `user_id`. If the frontend hardcodes it, the UX demo will be confusing.
>
> **Recommendation:** Add a minimal "user picker" dropdown on the checkout page that populates `user_id` from the existing `GET /users` endpoint. This takes 30 minutes and makes the demo credible without implementing auth.

**Concern 3 — No CORS configuration on gateway**
> The Next.js frontend (likely `localhost:3000`) hitting the gateway (`localhost:8000`) will be blocked by CORS. This needs to be configured in the FastAPI gateway.
>
> **Recommendation:** Add FastAPI `CORSMiddleware` with `allow_origins=["http://localhost:3000"]` to gateway `main.py` as part of Task 6.

---

## Ivy (QA Engineer)

**Concern 1 — No test for the sad path: out-of-stock order**
> Success criteria only check the happy path. The most important test for an order system is the failure case: what happens when a product is out of stock?
>
> **Recommendation:** Add to Success Criteria: "POST /api/orders returns 412 when inventory is unavailable" (this was already added in the final plan — ✅ confirmed).

**Concern 2 — Kafka consumer lag is invisible**
> The CQRS worker runs as a separate process. In the smoke test (Task 11), if the tester checks MongoDB immediately after placing an order, the event may not have been consumed yet. This will look like a bug.
>
> **Recommendation:** Add a note to the smoke test: "Wait 2–3 seconds after order placement before querying MongoDB, or monitor worker logs for consumption confirmation."

**Concern 3 — No integration test for checkout-service payment failure rollback**
> The compensating flow (release inventory on payment failure) added per Sage's concern is critical but has no test coverage.
>
> **Recommendation:** Add to Task 11 smoke test: manually test payment failure path by temporarily making payment-service return an error, and verify inventory is released (quantity_reserved decrements back).

---

## Remy (Producer) — Final Rulings

| # | Concern | Ruling |
|---|---------|--------|
| S1 | Proto gate before service coding | ✅ **Adopted** — added explicit gate note to Phase 1 in plan |
| S2 | SELECT FOR UPDATE in inventory | ✅ **Adopted** — called out in Phase 2 implementation notes |
| S3 | Inventory release on payment failure | ✅ **Adopted** — added to Phase 3 checkout-service flow |
| N1 | Split Task 8 into 8a/8b | ✅ **Adopted** — improves visibility, no scope change |
| N2 | User picker dropdown | ✅ **Adopted** — 30 min, makes demo credible |
| N3 | CORS middleware on gateway | ✅ **Adopted** — added to Task 6 |
| I1 | Out-of-stock success criteria | ✅ Already in plan |
| I2 | Kafka consumer lag note in smoke test | ✅ **Adopted** — added to Task 11 notes |
| I3 | Payment failure rollback smoke test | ✅ **Adopted** — added to Task 11 |

### Scope Changes from Consilium
- No tasks removed (scope remains manageable)
- Task 8 split into 8a (bootstrap) + 8b (product listing + cart) for better tracking
- checkout-service Phase 3 gains one compensating transaction: `ReleaseInventory` on payment failure
- Task 6 (gateway) gains CORS middleware
- Task 11 (smoke test) gains two additional test scenarios

### Remy's Assessment
> Sprint 1 scope is **aggressive but achievable** in 3–4 days. The proto sequencing risk (Sage's S1) is the biggest threat to the timeline — if the proto work slips, all 4 services are blocked. Recommend the dev team treats Task 1 as a **blocker** and completes it before any other backend work starts. Frontend (Nova) can proceed in parallel after Task 1 is done, since it only needs the gateway's REST interface — not the gRPC internals.

---

## Consilium Sign-off

- ✅ Sage — concerns addressed
- ✅ Nova — concerns addressed
- ✅ Ivy — concerns addressed
- ✅ Remy — plan approved for execution

**Sprint 1 plan is READY. Dev team can begin.**
