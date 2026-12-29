---
id: T01
feature: stock-list
status: todo
depends-on: [T03]
owner: Frontend lead
estimate: 6h
verify: npm test -- stock-list
---

# T01 - List orders and toggle status

## 1. Goal

Render the day's orders from the sync API and let the baker flip one between unpaid
and paid, updating the unpaid total in place.

## 2. Context
- Why: serves US1, US2 and FR2; the total follows US3 and FR3.
- Preconditions: T03 is complete; migration 0002 is applied;
  GET /orders?market_day_id={id}, GET /orders/day-total?market_day_id={id}, and
  PATCH /orders/{id} reachable.
- Contract / integration owner: [BACKEND_SCHEMA.md](../../../BACKEND_SCHEMA.md), API
  contract owned by the backend lead.
- UI contract / pattern: [design/patterns/01-stock-list.md](../../../design/patterns/01-stock-list.md)

## 3. Steps
1. Read the contract and root [DESIGN.md](../../../DESIGN.md) before editing.
2. Create design/tokens.json and src/components/ui/button.tsx from the root contract.
3. Build the row component from the approved button and row patterns.
4. Wire GET /orders?market_day_id={id} and
   GET /orders/day-total?market_day_id={id}, then PATCH on toggle with an
   optimistic row update.
5. Recompute the unpaid total from the rows after each change.
6. Emit order_paid with order id and market_day_id and no customer PII.
7. Render the declared viewports and states, then capture the evidence.

## 4. Files touched
- create: design/tokens.json, src/components/ui/button.tsx,
  src/features/stock-list/OrderRow.tsx, src/features/stock-list/useOrders.ts
- modify: src/routes/StockList.tsx

## 5. Acceptance / Done when
- [ ] Rows render customer name, item, quantity, pickup slot, status, and amount.
- [ ] Toggling status updates the row and the total within one render.
- [ ] Empty, loading, error, and sync-pending states are reachable and correct.
- [ ] order_paid contains order id and market_day_id with no customer PII.
- [ ] Verify passes: `npm test -- stock-list` -> all tests pass.
- [ ] Every applicable UI hard gate passes or has an accepted waiver.

## 6. Evidence
- US1, US2 -> src/features/stock-list/OrderRow.tsx -> `npm test -- stock-list` ->
  test log at evidence/T01-test.log.
- US3 -> total recompute -> covered by the same run.
- Viewport/state, locale, and browser renders per the contract, attached to the
  feature record.
- Keyboard and screen-reader review -> evidence/T01-keyboard-screen-reader.md.
- order_paid analytics -> event assertion in evidence/T01-test.log; no customer PII.

## 7. Depends on / blocks
- Depends on: T03.
- Blocks: T02.

## 8. Notes & risks
- Last-write-wins conflicts surface as a sync pending badge, not a silent overwrite.

## 9. Links
- Feature: [01-stock-list.md](../../01-stock-list.md)
- Root: [PRD.md](../../../PRD.md) - [TRD.md](../../../TRD.md) -
  [APP_FLOW.md](../../../APP_FLOW.md)
- Data: [BACKEND_SCHEMA.md](../../../BACKEND_SCHEMA.md)
- Design: [DESIGN.md](../../../DESIGN.md) -
  [UI contract](../../../design/patterns/01-stock-list.md)
