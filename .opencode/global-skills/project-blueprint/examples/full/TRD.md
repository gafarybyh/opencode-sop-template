# Kedai Roti Pre-order - Technical Requirements

## 0. Header
| Field | Value |
|---|---|
| Status | draft |
| Owner | Engineering lead |
| Reviewers | Product lead |
| Last updated | 2026-03-12 |
| Version | v0.2 |
| Related | [PRD.md](PRD.md) |

**Change log**
| Version | Date | Author | Change |
|---|---|---|---|
| v0.1 | 2026-03-12 | Engineering lead | Initial draft |
| v0.2 | 2026-03-12 | Engineering lead | Align endpoints, pickup slot, and PII scope |

## 1. Overview

A static web client that keeps the order list on the device and syncs to one small
API when a connection exists. This document covers the client, the sync API, and
storage. Detailed tables live in the schema document; build order lives in the plan.

## 2. Technical scope
- In scope: order list client, sync API, PostgreSQL schema.
- Out of scope: payments, customer accounts, notifications, admin tooling, menu
  management, and price editing.
- Constraints inherited from the PRD: WCAG 2.2 AA, responsive from 360px.

## 3. Functional requirements
| ID | Requirement | Traces to (PRD) | Priority (MoSCoW) | Acceptance |
|---|---|---|---|---|
| FR1 | Create an order with name, item, quantity, price, and pickup slot (HH:MM) | US1 | Must | POST returns 201 with the stored order |
| FR2 | Flip an order between unpaid and paid | US2 | Must | PATCH returns the new status and the row shows it |
| FR3 | Compute the unpaid total per market day | US3 | Should | GET /orders/day-total?market_day_id={id} equals the sum of unpaid orders |
| FR4 | Snapshot the manually entered unit price at creation | US1, REQ-PRICE-001 | Must | Editing a price later leaves existing orders unchanged |

## 4. Non-functional requirements (numbers required)
| Area | Requirement | Target |
|---|---|---|
| Performance | Order list interactive on 3G | p95 LCP < 2.5 s |
| Capacity | Orders per market day | 200 |
| Reliability | Sync availability | 99.5% monthly |
| Scalability | Bakers per instance | 1 |
| Security | Auth posture in P1 | device-local data, no accounts |
| Accessibility | Standard | WCAG 2.2 AA |
| Maintainability | Unit coverage on order rules | >= 80% lines |

- These targets are engineering commitments set in this document for P1, not PRD
  facts; if one must change, change it here and inform the product lead. The LCP and
  coverage rows are the exception: the PRD Sec. 7 quality gate owns those two, so
  change them there and mirror the value here.

## 5. System architecture
- **Pattern & why:** static client plus one small API; server rendering adds nothing
  for a single-baker list.
- **Diagram (derived view):** Mermaid `flowchart LR`, mirroring the component table.

```mermaid
flowchart LR
  U[Browser] -->|HTTPS| A[Sync API]
  A -->|SQL| DB[(PostgreSQL)]
```

- **Components & responsibilities:**
  | Component | Responsibility | Technology |
  |---|---|---|
  | Client | Order list, local cache, status toggle | TypeScript, Vite |
  | Sync API | Validate and persist orders | Node 22, Fastify |
  | Database | Orders and price snapshots | PostgreSQL 16 |
- **Data flow:** client form -> POST /orders -> validation -> insert -> 201 -> list
  refresh from the local cache.

## 6. Tech stack & constraints
- TypeScript, Vite, Fastify, PostgreSQL 16.
- Rejected: server-side rendering (no SEO need), a document store (totals and price
  rules are relational).

## 7. Data design (high level)
- Relational store; the order is the only aggregate in P1.
- Price source: the baker enters unit price manually in the add-order form; no menu
  entity or price-edit API exists in P1.
- Consistency: strong within one order, eventual between devices.
- Retention: orders kept 12 months, then archived.
- Link: [BACKEND_SCHEMA.md](BACKEND_SCHEMA.md)

## 8. Interfaces & integrations
| Interface | Type (REST/GraphQL/event) | Auth | Rate limit | Notes |
|---|---|---|---|---|
| GET /orders?market_day_id={id} | REST | none in P1 | 60 rpm/device | list orders for the selected market day |
| POST /orders | REST | none in P1 | 60 rpm/device | create with price snapshot |
| PATCH /orders/{id} | REST | none in P1 | 60 rpm/device | status change only |
| GET /orders/day-total?market_day_id={id} | REST | none in P1 | 60 rpm/device | read-only unpaid sum for the selected market day |

- External dependencies: none in P1.

## 9. Security & compliance
- Threat model: shared market device; no accounts in P1.
- Data sensitivity: customer name is PII; customer phone is out of scope in P1.
- Controls: input validation, output encoding, HTTPS only, no PII in logs.
- Secrets management: environment variables, rotated by the maintainer.

## 10. Observability
- Logging: request id, route, status, latency; never customer name.
- Metrics: sync error rate, p95 latency, orders created per day.
- Analytics: order_created and order_paid events carry order id and market_day_id
  with no customer PII.
- Alerting: sync error rate above 2% for 10 minutes pages the maintainer.

## 11. Deployment, migration & rollout
- Environments: local, staging, production.
- Migration strategy: forward-only migrations; expand-then-contract for destructive
  changes.
- Rollout: single deploy; rollback by redeploying the previous build.
- Smoke checks: create an order and read the day total.

## 12. Assumptions, dependencies & technical risks
- Assumption: one baker per device and per instance (default if wrong: add baker
  identity, auth, and a schema discriminator before P1).
- **Technical risks**
  | Risk | Likelihood | Impact | Mitigation |
  |---|---|---|---|
  | Offline edits conflict | med | med | last write wins with a visible sync warning |
  | Day total drifts from rows | low | high | recompute the total from rows on each read |

## 13. Open questions
| # | Question | Owner | Needed by |
|---|---|---|---|
| - | No technical open questions; Q1 stays owned by PRD Sec. 11 | - | - |

## 14. Acceptance / Definition of Done (technical)
- [ ] Every Must FR meets its acceptance and has a test.
- [ ] Every NFR target is measurable and has a check.
- [ ] No PII in logs, verified on staging.

## 15. Links
- Upstream: [PRD.md](PRD.md) - Data model: [BACKEND_SCHEMA.md](BACKEND_SCHEMA.md)
- Flow: [APP_FLOW.md](APP_FLOW.md) - Plan: [IMPLEMENTATION_PLAN.md](IMPLEMENTATION_PLAN.md)
