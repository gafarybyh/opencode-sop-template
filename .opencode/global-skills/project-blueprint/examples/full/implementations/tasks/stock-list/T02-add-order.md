---
id: T02
feature: stock-list
status: todo
depends-on: [T01, T03]
owner: Frontend lead
estimate: 6h
verify: npm test -- stock-list
---

# T02 - Add order form

## 1. Goal

Create an order with customer name, item, quantity, unit price, and pickup slot in
HH:MM format, then show it as unpaid in the selected market day's list and total.

## 2. Context
- Why: serves US1 and US3 through FR1, FR3, FR4, and REQ-PRICE-001.
- Preconditions: T01 and T03 are complete; migration 0002 is applied;
  GET /orders?market_day_id={id}, GET /orders/day-total?market_day_id={id}, and
  POST /orders are reachable.
- Contract / integration owner: [TRD.md](../../../TRD.md) and
  [BACKEND_SCHEMA.md](../../../BACKEND_SCHEMA.md), owned by the backend lead.
- UI contract / pattern: [01-stock-list.md](../../../design/patterns/01-stock-list.md).

## 3. Steps
1. Read the feature contract, root [DESIGN.md](../../../DESIGN.md), and app flow.
2. Create src/components/ui/input.tsx, then build the form from the approved button
   and input patterns.
3. Validate required fields, quantity > 0, price >= 0, and pickup slot as HH:MM;
   keep input and focus the first invalid field on failure.
4. Wire POST /orders with the unit price snapshot; refresh the list and day total
   after success, or save locally with a sync pending badge while offline.
5. Emit order_created with order id and market_day_id and no customer PII after success.
6. Warn when the same customer, item, and slot already exist; let the baker keep the
   existing row and drop the new entry, or correct the new entry before saving.
7. Render every declared viewport and state, then capture the required evidence.

## 4. Files touched
- create: src/components/ui/input.tsx, src/features/stock-list/AddOrderForm.tsx
- modify: src/features/stock-list/useOrders.ts, src/routes/StockList.tsx

## 5. Acceptance / Done when
- [ ] A valid submission creates exactly one unpaid order with the captured price.
- [ ] Pickup slot accepts valid HH:MM values and rejects invalid times.
- [ ] The new row appears without a reload and the total rises by quantity x price.
- [ ] Invalid submission keeps input and focuses the first invalid field.
- [ ] A duplicate customer, item, and slot warns with the existing row and allows
  keep or discard.
- [ ] order_created contains order id and market_day_id with no customer PII.
- [ ] Verify passes: `npm test -- stock-list` -> all tests pass.
- [ ] Every applicable UI hard gate passes or has an accepted waiver.

## 6. Evidence
- US1, FR1, FR4 -> AddOrderForm.tsx and useOrders.ts -> `npm test -- stock-list` ->
  test log at evidence/T02-test.log.
- US3, FR3 -> total update -> automated result plus
  evidence/T02-add-order-mobile.png.
- Validation and keyboard review -> evidence/T02-form-keyboard.md.
- Duplicate order warning and keep/correct choice ->
  evidence/01-stock-list-duplicate-warning.png.
- Add-order states: saving, inline field errors, and offline save notice ->
  evidence/01-stock-list-add-order-states.png.
- Indonesian and English renders in current Chrome, Safari, and Firefox ->
  evidence/T02-locales-browsers.md.
- order_created analytics -> event assertion in evidence/T02-test.log; no customer PII.

## 7. Depends on / blocks
- Depends on: T01 and T03.
- Blocks: none.

## 8. Notes & risks
- Disable duplicate submission while save is pending and show the sync pending badge.
- Never recalculate a stored order price from a later menu price.

## 9. Links
- Feature: [01-stock-list.md](../../01-stock-list.md)
- Root: [PRD.md](../../../PRD.md) - [TRD.md](../../../TRD.md) -
  [APP_FLOW.md](../../../APP_FLOW.md)
- Data: [BACKEND_SCHEMA.md](../../../BACKEND_SCHEMA.md)
- Design: [DESIGN.md](../../../DESIGN.md) -
  [UI contract](../../../design/patterns/01-stock-list.md)
