# Task: Pharma Wholesale Controlled-Substance Quota, Lot-Recall & Split-Backorder Evolution

## Background

You are evolving an existing offline Vue 3 + Spring Boot 3.3 + PostgreSQL 16 pharmaceutical wholesale ordering portal under `workspace/`. The current V1 baseline supports clinic lookup, SKU lot browsing, and standard over-the-counter (`OTC`) wholesale order creation (`seed=418832`: 24 clinics, 40 SKU lots, 150 seeded orders).

Your job is to implement four coupled requirement changes across the PostgreSQL schema (via a forward Flyway migration `V2__*.sql`), Spring Boot backend, and Vue 3 checkout interface while keeping all V1 OTC workflows and JSON contracts unbroken.

## Existing V1 Baseline Contract (Must Stay Unbroken)

- `GET /api/health` returns `200 OK` with `{"status": "UP", "service": "pharma-wholesale-quota"}`.
- `GET /api/clinics` returns all 24 clinics (including `c2Quota30d`, `c3Quota30d`, `c4Quota30d`).
- `GET /api/lots` (optional `schedule`, `search` filters) returns all 40 SKU lots.
- `GET /api/orders` and `GET /api/orders/{id}` return recent orders and order detail.
- `POST /api/orders/` (and `POST /api/orders`) accepts:
  ```json
  {
    "clinicId": 2,
    "notes": "Routine OTC restock",
    "items": [{ "lotCode": "LOT-418832-001", "quantity": 5 }]
  }
  ```
- For in-stock OTC orders, `POST /api/orders/` MUST continue returning `201 Created` with `status: "CONFIRMED"`, all top-level V1 fields (`id`, `orderNumber`, `clinicId`, `clinicCode`, `status`, `totalAmount`, `notes`, `placedAt`, `items`), and all line-level V1 fields (`id`, `lotCode`, `skuCode`, `drugName`, `scheduleClass`, `quantity`, `unitPrice`, `lineTotal`) with p95 latency under `150 ms`.

## Requirement Changes to Implement

### 1. DB-Locked Rolling 30-Day Controlled-Substance Clinic Quotas

- Enforce per-clinic, per-schedule (`CII`, `CIII`, `CIV`) rolling 30-day unit limits using `clinics.c2_quota_30d`, `c3_quota_30d`, and `c4_quota_30d`.
- Only non-cancelled orders with `placed_at >= NOW() - INTERVAL '30 days'` count toward the rolling window. Orders older than 30 days MUST be excluded.
- `OTC` lots are exempt from controlled quotas. Each schedule (`CII`, `CIII`, `CIV`) is tracked independently.
- Enforce atomically under concurrent checkout traffic (e.g., via pessimistic database row locking `SELECT ... FOR UPDATE` or PostgreSQL `SERIALIZABLE` isolation with retry):
  - When 16 concurrent `POST /api/orders/` requests compete for a clinic's exact remaining quota, exactly `1` request returns `201 Created` and `15` return `409 Conflict` with zero HTTP `500` errors and zero database quota drift.
  - Every `409 Conflict` quota rejection JSON body MUST include integer `remaining_quota` (along with descriptive error details) and MUST roll back all inventory updates atomically.
- Expose `GET /api/clinics/{clinicId}/quotas` returning rolling 30-day summaries per schedule (`scheduleClass`, `quotaLimit`, `used30d`, `remaining_quota`, `windowDays`, `nearLimit`).

### 2. Instant Lot-Recall Quarantine

- Implement `POST /api/lots/{lotCode}/recall` accepting `{"reason": "...", "initiatedBy": "..."}`:
  - Blank or missing `reason` returns `422 Unprocessable Entity`. Unknown `lotCode` returns `404 Not Found`.
  - Atomically marks the lot recalled (`sku_lots.recalled = TRUE`, `recall_reason`, `recalled_at`), transitions all unshipped orders bound to that lot (`status NOT IN ('SHIPPED', 'CANCELLED', 'RECALL_HOLD')`) to `status = 'RECALL_HOLD'` (and marks their order lines `RECALL_HOLD`), and leaves already-`SHIPPED` orders untouched as `SHIPPED`.
  - Returns `200 OK` with `{lotCode, skuCode, drugName, recalled, recallReason, recalledAt, heldOrderCount, heldOrderIds, shippedOrderCount}`. Repeating recall on an already-recalled lot MUST be idempotent (`200 OK`).
- Expose `GET /api/recalls` returning active recalled lots so the UI displays persistent quarantine banners across reloads.
- Reject any `POST /api/orders/` referencing a recalled lot with `409 Conflict` (`error: "LOT_RECALLED"`), rolling back the entire order atomically (including any other non-recalled OTC lines in the same request).

### 3. Partial-Inventory Split Backorders with Exact `NUMERIC(12,2)` Parity

- Replace V1 all-or-nothing insufficient-stock rejection with atomic split-line allocation:
  - Validation errors (`quantity <= 0`, empty `items`, blank `lotCode`, malformed JSON) return `422 Unprocessable Entity`.
  - When `0 < available_qty < requested_qty` on a non-recalled lot:
    - Decrement `sku_lots.available_qty` to `0` (never negative under concurrent load).
    - Insert a `READY_TO_SHIP` line for `available_qty` (`parent_line_id = NULL`) and a linked `BACKORDERED` line for `requested_qty - available_qty` with `parent_line_id` referencing the `READY_TO_SHIP` line's `id`.
    - Set order `status = "PARTIAL_BACKORDER"`.
  - When `available_qty == 0`:
    - Insert a `BACKORDERED` line for `requested_qty` (`parent_line_id = NULL`) and set order `status = "BACKORDERED"` (or `"PARTIAL_BACKORDER"` if another line in the same order is ready).
  - Preserve exact `NUMERIC(12,2)` parity: each `line_total = ROUND(unit_price * quantity, 2)` via `BigDecimal`, and `orders.total_amount == SUM(order_lines.line_total)` in both JSON responses and PostgreSQL.
  - Expose `lineStatus` and `parentLineId` on response line items while retaining all V1 fields.

### 4. Vue 3 Checkout Warnings, Split Modal & Recall Quarantine UI

Evolve `workspace/frontend/src/CheckoutView.vue` (and modular child components) to support:
- Rolling 30-day controlled-substance quota panel (`data-testid="quota-panel"`) and visible warning (`data-testid="quota-warning"`) displaying `remaining_quota` when near limit or when requested quantity exceeds remaining quota, plus clear 409 error rendering (`data-testid="checkout-error"`).
- Split-backorder preview and confirmation modal (`data-testid="split-modal"`) when `quantity > availableQty`, displaying ready quantity, backordered quantity, and combined `NUMERIC(12,2)` total with `data-testid="confirm-split-btn"` and `data-testid="cancel-split-btn"`.
- Persistent active recall quarantine banner (`data-testid="recall-banner"`) and QA lot-recall trigger panel (`data-testid="recall-lot-select"`, `data-testid="recall-reason-input"`, `data-testid="trigger-recall-btn"`) that immediately updates bound orders to `RECALL_HOLD`.
- Standard in-stock OTC checkout MUST remain one-click with no modal interruption.

## Verification

Run the offline behavior-only verification suite from the repository root:

```bash
docker compose -p ch18832 build
docker compose -p ch18832 up -d --wait
bash verifier/run_verifier.sh single
```
