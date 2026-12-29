---
status: draft
last-updated: 2026-03-12
owner: Product lead
---

# Kedai Roti Pre-order - Glossary

## 1. Terms

| Term | Definition (one sentence) | Aliases (do not use) | Owner | Source of truth |
|---|---|---|---|---|
| Market day | The selling date that groups one day's orders. | selling day, event | Product lead | [PRD.md](PRD.md) Sec. 6 |
| Order | A customer's request for a quantity of one item on a market day. | booking, preorder | Product lead | [PRD.md](PRD.md) Sec. 6 |
| Pickup slot | The 24-hour HH:MM time at which a customer collects an order. | time slot, pickup time | Product lead | [BACKEND_SCHEMA.md](BACKEND_SCHEMA.md) Sec. 5 |
| Unpaid total | The sum of amounts for orders whose status is unpaid on one market day. | balance, outstanding | Product lead | [PRD.md](PRD.md) Sec. 6 |

## 2. Deprecated terms

| Retired term | Replaced by | Date | Reason |
|---|---|---|---|
| preorder | Order | 2026-03-12 | the product word is order; preorder is the channel |

## 3. Naming rules

- Product term: singular, lowercase, the exact spelling used in prose.
- Code identifiers: `market_day_id`, `pickup_slot`, `unit_price` in the schema.
- UI copy: sentence case; the row label is "Paid" or "Unpaid".
- Language: English term in code and API; Indonesian copy keeps "pesanan" for order.

## 4. Open questions

| # | Question | Owner | Needed by |
|---|---|---|---|
| - | No BLOCKING term question; Q1 stays owned by PRD Sec. 11 | - | - |

## 5. Links

- [PRD.md](PRD.md) - [TRD.md](TRD.md) - [BACKEND_SCHEMA.md](BACKEND_SCHEMA.md)
- [APP_FLOW.md](APP_FLOW.md) - [DESIGN.md](DESIGN.md)
- Decisions: [ADR-001](decisions/ADR-001-local-first-sync.md)
