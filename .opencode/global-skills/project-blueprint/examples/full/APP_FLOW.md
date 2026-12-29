# Kedai Roti Pre-order - App Flow

## 0. Header
| Field | Value |
|---|---|
| Flow | Home baker records a pickup order |
| Type | user flow |
| Persona | Home baker |
| Covers (PRD) | US1, US2, US3 |
| Status | draft |
| Last updated | 2026-03-12 - Version v0.2 |

## 1. Goal & scope
- Goal (outcome): the order is recorded and marked paid before pickup, and the
  unpaid day total stays accurate.
- In scope: order list screen, add order form, status toggle, unpaid day total.
- Out of scope: customer-facing pages and receipts.

## 2. Preconditions & postconditions
- Preconditions: a market day is selected.
- Postconditions (success): the order is stored with status unpaid and appears in
  the selected day's list.
- Postconditions (abandon): the draft order is discarded and nothing is written.

## 3. Entry points
| Entry point | Type | User context / intent | Landing screen |
|---|---|---|---|
| Morning setup | direct | fresh day, list empty | Order list |
| Returning mid-day | direct | list already has orders | Order list |

## 4. Notation legend
- **Entry** - where a path starts.
- **Action** - what the user does (tap, submit, choose).
- **Decision** - a branch on a condition.
- **End-state** - success, failure, or exit.

## 5. Primary flow (happy path)
| # | Screen / state | User action | Advances via (hotspot) | Data shown / entered |
|---|---|---|---|---|
| 1 | Order list | Tap add | Add button | day, unpaid total |
| 2 | Add order | Fill name, item, quantity, price, slot (HH:MM) | Save | name, item, quantity, price, slot (HH:MM) |
| 3 | Order list | Tap the row status | Status toggle | status, new day total |
| 4 | End-state | - | - | confirmation |

## 6. Decision points
- At step 2, if a required field is empty -> stay on the form with the field marked;
  else -> save and return to the list.

## 7. Alternate & error paths
| Trigger | Path | Recovery / next step |
|---|---|---|
| Validation error | inline error under the field | keep input, focus the field |
| Offline / timeout | save locally, show a sync pending badge | retry when online |
| Duplicate order | warn with the existing row | keep or discard |
| Empty day | empty state with the add action | add the first order |

## 8. Screen states
| Screen | empty | loading | error | ready | sync-pending |
|---|---|---|---|---|---|
| Order list | no orders yet plus add action | skeleton rows | retry banner | list with totals | sync pending badge |
| Add order | blank form | saving | inline field errors | returns to the list | offline save notice |

## 9. Data per step (what the user sees / enters)
| Step | Reads (source) | Writes / submits | Notes |
|---|---|---|---|
| 1 | day, unpaid total | - | totals come from orders |
| 2 | - | name, item, quantity, price, slot (HH:MM) | price follows REQ-PRICE-001 |
| 3 | status, amount | status | paid or unpaid |

## 10. Diagram

```mermaid
flowchart TD
  A([Entry: order list]) --> B[Add order form]
  B --> C{Valid?}
  C -->|yes| D[Save order]
  C -->|no| B
  D --> E([Order recorded])
```

- The tables above own the facts; this diagram is a derived view.

## 11. Accessibility & edge considerations
- Keyboard: add button, form fields, and row toggle follow DOM order.
- Reduced motion: no essential information depends on animation.
- Copy: plain language for empty and error states.

## 12. Open questions

No open questions for this flow.

## 13. Links
- Upstream: [PRD.md](PRD.md) - [TRD.md](TRD.md) - Data: [BACKEND_SCHEMA.md](BACKEND_SCHEMA.md)
- Design: [DESIGN_BRIEF.md](DESIGN_BRIEF.md) - [DESIGN.md](DESIGN.md)
- Feature contract: [01-stock-list](design/patterns/01-stock-list.md)
