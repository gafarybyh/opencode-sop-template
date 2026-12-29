# Kedai Roti Pre-order - Product Requirements

## 0. Header
| Field | Value |
|---|---|
| Status | draft |
| Owner | Product lead |
| Reviewers | Design lead, Engineering lead |
| Last updated | 2026-03-12 |
| Version | v0.2 |

**Change log**
| Version | Date | Author | Change |
|---|---|---|---|
| v0.1 | 2026-03-12 | Product lead | Initial draft |
| v0.2 | 2026-03-12 | Product lead | Define pickup slot format and align delivery scope |

## 1. TL;DR
- Home bakers take orders over chat and lose track of pickup slots.
- Kedai Roti gives one order list per market day with payment status.
- Success is fewer missed pickups per market day.

## 2. Problem statement

A home baker selling 20-60 items per market day keeps orders in a chat thread. The
picker-upper list lives in memory, so a paid order is marked twice and an unpaid one
is handed over. The baker needs one list, readable at a glance on a phone, with a
paid or unpaid state.

- Evidence: 6 interviews with home bakers at two weekend markets (March 2026); 4
  described a double-marked or handed-over unpaid order in the last month. See
  [DISCOVERY.md](DISCOVERY.md) F1 and F2.

## 3. Goals & success metrics
| Goal | Metric | Baseline | Target | Guardrail (must not regress) | By when | How measured |
|---|---|---|---|---|---|---|
| Fewer missed pickups | Missed pickups per market day | 4 | 1 | No unpaid order handed over without a warning | 2026-06-30 | two-week tally from the current paper log |
| Less double marking | Orders marked paid twice per day | 5 | 0 | Order edit latency stays under 300 ms p95 | 2026-06-30 | two-week tally from the current paper log |

## 4. Non-goals / out of scope
- Customer accounts and customer-facing pages.
- Online payment and delivery routing.
- Menu management and price editing.

## 5. Users & personas
- **Home baker** - sells 20-60 items per day, works from a phone at a market stall,
  needs the list and the money still owed at a glance.
  - Evidence: 6 interviews; all six kept orders in chat, four lost track of an
    unpaid order. See [DISCOVERY.md](DISCOVERY.md) F1-F3.

## 6. User stories & acceptance criteria

- **US1** (Must) As a home baker, I want to add an order with customer name, item,
  quantity, and pickup slot (HH:MM) so that nothing is forgotten.
  - Acceptance: Given an empty order list, when I add an order with name, item,
    quantity, and slot (HH:MM), then it appears under that market day with status unpaid.
- **US2** (Must) As a home baker, I want to mark an order paid so that I know who
  still owes money.
  - Acceptance: Given an unpaid order, when I mark it paid, then the row shows paid
    and the unpaid total drops by that order amount.
- **US3** (Should) As a home baker, I want the unpaid total per market day so
  that I can reconcile cash at closing.
  - Acceptance: Given mixed statuses, when the list loads, then the unpaid total is
    shown once at the top.
- **REQ-PRICE-001** (Must) Every order stores the unit price entered manually at
  creation; a later price edit never changes an existing order.

## 7. Non-functional constraints (product level)
- Accessibility: WCAG 2.2 AA.
- Localization: Indonesian and English, IDR currency format.
- Compatibility: current Chrome, Safari, and Firefox; responsive from 360px,
  reflow without horizontal scroll at 320px (WCAG 2.2 AA).
- Offline tolerance: the list renders from local data and a new order saves locally
  with a sync pending badge until sync succeeds.
- Quality gate before P1 exit: p95 LCP under 2.5 s on 3G and at least 80% unit
  coverage on order rules.

## 8. Assumptions & dependencies
- Assumption: one baker per device and per instance (default if wrong: add baker
  identity, sign-in, and a schema discriminator before build starts).
- Dependency: none external in this release.
- Dependency: market day rows are seeded by ops before P1 ships; no screen creates
  or edits a market day, and a missing seed is an ops failure, not a build gap.

## 9. Risks
| Risk | Likelihood | Impact | Mitigation |
|---|---|---|---|
| No signal at the stall | high | med | list works from local storage and syncs later |
| Prices change mid-market | med | med | price snapshot per order |

## 10. Milestones / phasing
- P1 - order list, payment status, per-day totals, accessibility, and analytics - 2026-05-15
- P2 - export decision - 2026-06-30

## 11. Open questions
| # | Question | Owner | Needed by |
|---|---|---|---|
| Q1 | OPTIONAL: should the day list export to CSV? TBD | Product lead | before P2 |

## 12. Definition of done / release criteria
- [ ] Every Must story meets its acceptance criteria.
- [ ] Keyboard and screen-reader pass on the order list.
- [ ] Analytics events for add order and mark paid exist.
- [ ] Both success metrics are instrumented and owned by the product lead; both
      guardrails are monitored at each phase exit.
- [ ] Every persona and baseline claim still cites [DISCOVERY.md](DISCOVERY.md).

## 13. Links
- Evidence: [DISCOVERY.md](DISCOVERY.md) - Terms: [GLOSSARY.md](GLOSSARY.md)
- [TRD.md](TRD.md) - [APP_FLOW.md](APP_FLOW.md) - [DESIGN_BRIEF.md](DESIGN_BRIEF.md)
- [BACKEND_SCHEMA.md](BACKEND_SCHEMA.md) - [DESIGN.md](DESIGN.md)
- [IMPLEMENTATION_PLAN.md](IMPLEMENTATION_PLAN.md) - Decisions: `decisions/`
