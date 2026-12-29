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
| ID | Requirement | Traces to (PRD) | Priority (MoSCoW) | Acceptance | Verify by |
|---|---|---|---|---|---|
| FR1 | Create an order with name, item, quantity, price, and pickup slot (HH:MM) | US1 | Must | POST returns 201 with the stored order | integration test |
| FR2 | Flip an order between unpaid and paid | US2 | Must | PATCH returns the new status and the row shows it | integration test |
| FR3 | Compute the unpaid total per market day | US3 | Should | GET /orders/day-total?market_day_id={id} equals the sum of unpaid orders | unit + integration test |
| FR4 | Snapshot the manually entered unit price at creation | US1, REQ-PRICE-001 | Must | Editing a price later leaves existing orders unchanged | unit test |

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
| Cost | Infra and vendor spend per month | <= USD 25 at P1 volume |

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
- Localization: Indonesian and English UI copy; IDR currency, no minor unit.
- Time and locale: timestamps stored in UTC, displayed in Asia/Jakarta; dates use
  `12 March 2026`, numbers use the locale format.
- Chosen: local-first sync; rejected: server-authoritative sync, which needs a
  connection at the stall. The trade-off is recorded in
  [ADR-001](decisions/ADR-001-local-first-sync.md).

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
- API contract: `openapi.yaml` is finalized before review; additive changes only in
  P1, with a two-week deprecation note for any removal.
- Versioning: unversioned path in P1; a breaking change moves to `/v2`.
- Error model: `{ error: { code, message, correlationId } }`; stable codes, no
  stack trace or customer name in the body.
- Idempotency: `Idempotency-Key` required on POST /orders, 24-hour window.
- Pagination: cursor by `created_at, id`; default 50, max 200; no offset in P1.
- Timeouts and retries: client 10 s timeout, two retries with jitter; server writes
  one row per idempotency key.

## 9. Security & compliance
- Threat model: STRIDE over the client-API-database data flow; the shared market
  device and the offline cache are the trust boundaries.
- Data sensitivity: customer name is PII; customer phone is out of scope in P1.
- Privacy: no accounts and no analytics identifier in P1, so no DPIA is required;
  revisit when customer phone or accounts are added.
- Controls: input validation, output encoding, HTTPS only, no PII in logs.
- Secrets management: environment variables, rotated by the maintainer.

## 10. Verification and test strategy

| Level | Scope | Tool / method | Environment | Gate | Owner |
|---|---|---|---|---|---|
| Unit | Order rules, price snapshot, day-total sum | Vitest | local + CI | >= 80% lines on order rules | Frontend lead |
| Integration | POST, PATCH, GET contracts and idempotency | Vitest + Testcontainers | CI + staging | every FR contract passes | Backend lead |
| End-to-end | add order, mark paid, read total | Playwright | staging | the three happy paths pass | Frontend lead |
| Accessibility | keyboard, screen reader, contrast, reflow at 320px | axe + manual VoiceOver/TalkBack | staging | no blocker; manual pass recorded | Engineering lead |
| Performance | p95 LCP < 2.5 s on 3G, edit latency < 300 ms | Lighthouse CI + API timing | staging | both thresholds hold for three runs | Engineering lead |
| Security | input validation, secrets, dependency scan | OWASP ZAP baseline + npm audit | CI + staging | no high finding; no secret in the bundle | Backend lead |
| Migration | 0002 apply, rollback, restore | staging rehearsal | staging | restore proof recorded before go-live | Backend lead |

- Test data: seeded market day plus 200 synthetic orders; no real customer name in
  fixtures; reset by re-running the seed.
- Flake policy: one retry for the network suite, quarantine after two failures, owner
  is the suite owner.
- Evidence: CI logs and the staging run link are attached to the feature task.
- Manual checks: keyboard, screen reader, and the 320px reflow are recorded at P1 exit.
- Out of scope: load beyond 200 orders per market day; revisit if capacity changes.

## 11. Observability
- Logging: request id, route, status, latency; never customer name.
- Metrics: sync error rate, p95 latency, orders created per day.
- Analytics: order_created and order_paid events carry order id and market_day_id
  with no customer PII.
- Guardrails: order edit latency p95 < 300 ms and an unpaid-handover warning is
  reviewed at each phase exit.
- Alerting: sync error rate above 2% for 10 minutes pages the maintainer.

## 12. Deployment, migration & rollout
- Environments: local, staging, production.
- Migration strategy: forward-only migrations; expand-then-contract for destructive
  changes.
- Rollout: single deploy; rollback by redeploying the previous build.
- Smoke checks: create an order and read the day total.
- Significant decisions: [ADR-001](decisions/ADR-001-local-first-sync.md) - see the
  ADR for status and consequences; a later sync change supersedes it rather than
  editing it.

## 13. Assumptions, dependencies & technical risks
- Assumption: one baker per device and per instance (default if wrong: add baker
  identity, auth, and a schema discriminator before P1).
- **Technical risks**
  | Risk | Likelihood | Impact | Mitigation |
  |---|---|---|---|
  | Offline edits conflict | med | med | last write wins with a visible sync warning |
  | Day total drifts from rows | low | high | recompute the total from rows on each read |

## 14. Open questions
| # | Question | Owner | Needed by |
|---|---|---|---|
| - | No technical open questions; Q1 stays owned by PRD Sec. 11 | - | - |

## 15. Acceptance / Definition of Done (technical)
- [ ] Every Must FR meets its acceptance and has a test.
- [ ] Every FR names a Verify by method and the test strategy covers every NFR.
- [ ] Every NFR target is measurable and has a check.
- [ ] Every PRD guardrail has a monitoring check.
- [ ] ADR-001 is accepted and linked from Sec. 6 and Sec. 12.
- [ ] No PII in logs, verified on staging.
- [ ] Rollout and rollback exercised in staging.

## 16. Links
- Upstream: [PRD.md](PRD.md) - Data model: [BACKEND_SCHEMA.md](BACKEND_SCHEMA.md)
- Flow: [APP_FLOW.md](APP_FLOW.md) - Plan: [IMPLEMENTATION_PLAN.md](IMPLEMENTATION_PLAN.md)
- Evidence: [DISCOVERY.md](DISCOVERY.md) - Terms: [GLOSSARY.md](GLOSSARY.md)
- Decisions: [ADR-001](decisions/ADR-001-local-first-sync.md)
