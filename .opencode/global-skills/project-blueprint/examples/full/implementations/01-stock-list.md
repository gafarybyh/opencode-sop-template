---
feature: stock-list
status: todo
depends-on: []
owner: Engineering lead
priority: must
estimate: 3d
ui: true
ui-contract: design/patterns/01-stock-list.md
---

# 01 - Stock list

## 1. Goal

The baker records a new order, sees every order for the selected market day, and can
flip one between unpaid and paid, with the unpaid total visible at the top.

## 2. Scope
- In: add order form, order list rows, status toggle, unpaid total, empty state.
- Out: day export, accounts, customer phone, pickup slot ranges.

## 3. Traceability
- PRD stories or requirements: US1, US2, US3, REQ-PRICE-001
- TRD requirements: FR1, FR2, FR3, FR4
- Screens / flow: [APP_FLOW.md](../APP_FLOW.md) - primary flow and screen states
- UI contract: [design/patterns/01-stock-list.md](../design/patterns/01-stock-list.md)
- Tables: [BACKEND_SCHEMA.md](../BACKEND_SCHEMA.md) - orders, market_days

## 4. Dependencies
- Internal prerequisite: T03 provides migration 0002 and the list, day-total, create,
  and patch endpoints before UI work.
- Unblocks (after): market-day export decision.

## 5. Tasks (index)
| ID | Task | File | Status | Depends on | Owner |
|---|---|---|---|---|---|
| T01 | List orders and toggle status | [tasks/stock-list/T01-list-orders.md](tasks/stock-list/T01-list-orders.md) | todo | T03 | Frontend lead |
| T02 | Add order form | [tasks/stock-list/T02-add-order.md](tasks/stock-list/T02-add-order.md) | todo | T01, T03 | Frontend lead |
| T03 | Provide schema and sync API | [tasks/stock-list/T03-sync-api.md](tasks/stock-list/T03-sync-api.md) | todo | - | Backend lead |

## 6. Acceptance / DoD
- [ ] Every order renders customer name, item, quantity, pickup slot, status, and amount.
- [ ] A valid new order appears as unpaid and increases the total by quantity x price.
- [ ] Pickup slot accepts valid HH:MM values and rejects invalid times.
- [ ] Toggling status updates the row and the unpaid total without a reload.
- [ ] Empty, loading, error, and sync-pending states match the contract.
- [ ] Migration 0002 and every declared sync endpoint pass their contract tests.
- [ ] order_created and order_paid events contain no customer PII.
- [ ] When ui: true, the UI contract acceptance criteria and hard gate pass.

## 7. Verify
- `npm test -- sync-api` closes the migration and endpoint contracts.
- `npm test -- stock-list` closes the row and total logic.
- Include the declared viewport/state renders and manual keyboard review required by
  the contract before marking done.
- Render Indonesian and English in current Chrome, Safari, and Firefox and attach the
  locale/browser evidence required by the contract.

## 8. Risks & notes
- Offline edits use last-write-wins; the row shows a sync pending badge.

## 9. Links
- [IMPLEMENTATION_PLAN.md](../IMPLEMENTATION_PLAN.md) - [PRD.md](../PRD.md)
- [TRD.md](../TRD.md) - [APP_FLOW.md](../APP_FLOW.md)
- [BACKEND_SCHEMA.md](../BACKEND_SCHEMA.md)
- Design: [DESIGN_BRIEF.md](../DESIGN_BRIEF.md) - [DESIGN.md](../DESIGN.md)
- UI contract: [design/patterns/01-stock-list.md](../design/patterns/01-stock-list.md)
