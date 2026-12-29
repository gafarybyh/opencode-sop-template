# Kedai Roti Pre-order - Implementation Plan

## 0. Header
| Field | Value |
|---|---|
| Owner | Engineering lead |
| Status | draft |
| Last updated | 2026-03-12 - Version v0.2 |
| Go-live | 2026-05-15 |

## 1. Objectives & success measures
Ship one order list a home baker can run one-handed at a stall, measured by missed
pickups per market day. Metrics live in [PRD.md](PRD.md) Sec. 3; the product lead
reviews benefits at each phase exit.

## 2. Scope & deliverables
- In scope: order list, add order, payment status, day total.
- Out of scope: accounts, payment, notifications.
- Key deliverables: working list, migration 0002 and sync API, approved root
  [DESIGN.md](DESIGN.md), feature contract, release notes.

## 3. Phases & milestones
| Phase | Goal | Milestone (exit criteria) | Status |
|---|---|---|---|
| P1 | Record and settle orders | list works offline, marks paid, total matches rows, keyboard and screen-reader pass recorded, and order analytics fire | todo |
| P2 | Export decision | CSV export decision is recorded | todo |

## 4. Features (index)
| # | Feature | Spec file | UI contract | Status | Depends on |
|---|---|---|---|---|---|
| 01 | Stock list | [implementations/01-stock-list.md](implementations/01-stock-list.md) | [contract](design/patterns/01-stock-list.md) | todo | - |

## 5. Dependencies & critical path
- T03 owns migration 0002 and the list, day-total, create, and patch endpoints before
  T01/T02 UI work.
- Critical path: T03 migration and sync API -> T01 list/toggle -> T02 add order ->
  day total audit.
- There are no inter-feature dependencies; feature 01 owns all scoped work through
  T01-T03.

```mermaid
flowchart LR
  B[T03 Schema and sync API] --> F[01 Stock list]
  F --> T[Day total audit]
```

- The tables and text own the facts; this diagram is a derived view.

## 6. Risk register
| Risk | Likelihood | Impact | Mitigation | Trigger / contingency | Owner |
|---|---|---|---|---|---|
| Old market phone | med | med | test on a 5-year-old device | slow render -> shrink bundle | Engineering lead |

## 7. RACI
| Area | Responsible | Accountable | Consulted | Informed |
|---|---|---|---|---|
| Order list UI and schema | Frontend and backend | Engineering lead | Design lead | Product lead |

## 8. Resources, timeline & go-live
Team: one frontend, one backend, half a designer. P1 exit 2026-05-15, P2 exit
2026-06-30; go-live is the P1 exit, and the optional CSV decision closes
2026-06-30 without blocking go-live.

## 9. Gates (entry / exit / go-live / handoff)
| Gate | Criteria (must pass) | Evidence | Decision owner |
|---|---|---|---|
| Exit P1 | create, pay, and total pass on staging with a recorded keyboard and screen-reader pass and analytics events | test report, recorded run, accessibility notes, and coverage plus performance report | Engineering lead |
| UI handoff | root DESIGN.md and the contract approved | design review notes | Product lead |
| Go-live | no open Blocker issue; smoke checks pass | smoke run log | Product lead |

## 10. Communication & change control
Weekly written status to the product lead; scope changes are approved in writing and recorded in the owning document.

## 11. Definition of done (project level)
Every Must story meets its acceptance criteria on the deployed build.

## 12. Links
- Specs: [PRD.md](PRD.md) - [TRD.md](TRD.md) - [APP_FLOW.md](APP_FLOW.md)
- Data: [BACKEND_SCHEMA.md](BACKEND_SCHEMA.md)
- Design: [DESIGN_BRIEF.md](DESIGN_BRIEF.md) - [DESIGN.md](DESIGN.md)
