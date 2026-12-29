---
id: T03
feature: stock-list
status: todo
depends-on: []
owner: Backend lead
estimate: 1d
verify: npm test -- sync-api
---

# T03 - Provide schema and sync API

## 1. Goal

Provide migration 0002 and the sync API for listing orders, reading a market-day
total, creating an order with a manual price snapshot, and changing payment status.

## 2. Context
- Why: serves US1, US2, and US3 through FR1, FR2, FR3, FR4, and REQ-PRICE-001.
- Preconditions: Node 22, Fastify, and PostgreSQL 16 are available; the TRD and schema
  are approved.
- Contract / integration owner: [TRD.md](../../../TRD.md) and
  [BACKEND_SCHEMA.md](../../../BACKEND_SCHEMA.md), owned by the backend lead.
- UI contract / pattern: N/A - backend task.

## 3. Steps
1. Read the TRD, schema, and implementation plan.
2. Create migrations/0002_add_pickup_slot.js and apply it forward; keep the 0001_init
   base unchanged.
3. Implement GET /orders?market_day_id={id},
   GET /orders/day-total?market_day_id={id}, POST /orders, and PATCH /orders/{id};
   validate the market day and payloads.
4. Snapshot the manually entered unit price, enforce HH:MM pickup slots and the
   unpaid/paid status set, and never log customer PII.
5. Add contract tests for day filtering, totals, price snapshots, status transitions,
   and log exclusion.

## 4. Files touched
- create: migrations/0002_add_pickup_slot.js, src/server/orders.ts,
  src/server/app.ts, tests/sync-api.test.ts

## 5. Acceptance / Done when
- [ ] Migration 0002 applies forward and its down migration rolls it back.
- [ ] List and day-total endpoints filter by market_day_id.
- [ ] POST /orders stores the manual price and HH:MM slot and returns 201.
- [ ] PATCH /orders/{id} changes status and the day total reflects the change.
- [ ] Logs contain no customer PII.
- [ ] Verify passes: `npm test -- sync-api` -> all tests pass.

## 6. Evidence
- FR1 and FR4 -> orders.ts -> create and price-snapshot tests ->
  evidence/T03-sync-api-test.log.
- FR2 and FR3 -> status and day-total tests -> evidence/T03-sync-api-test.log.
- Migration 0002 -> forward and rollback run -> evidence/T03-migration.log.

## 7. Depends on / blocks
- Depends on: none.
- Blocks: T01 and T02.

## 8. Notes & risks
- Reject missing or unknown market_day_id values rather than returning another day's
  orders or total.

## 9. Links
- Feature: [01-stock-list.md](../../01-stock-list.md)
- Root: [PRD.md](../../../PRD.md) - [TRD.md](../../../TRD.md) -
  [APP_FLOW.md](../../../APP_FLOW.md) - [IMPLEMENTATION_PLAN.md](../../../IMPLEMENTATION_PLAN.md)
- Data: [BACKEND_SCHEMA.md](../../../BACKEND_SCHEMA.md)
