# Kedai Roti Pre-order - Backend Schema

## 0. Header
| Field | Value |
|---|---|
| Status | draft |
| Owner | Engineering lead |
| Reviewers | Product lead |
| Last updated | 2026-03-12 |
| Version | v0.2 |
| DB engine & version | PostgreSQL 16 |
| Related | [TRD.md](TRD.md) |

## 1. Overview & purpose

One aggregate, `orders`, plus a `market_days` parent that groups orders for a selling
day. Prices are entered manually and snapshotted per order, so later price changes
never rewrite history.
Detailed types and meanings are below; the migration files remain authoritative on
structure.

## 2. Conventions
- Naming: snake_case, tables plural, columns singular.
- Primary keys: uuid v7, generated in the API.
- Timestamps: `created_at` and `updated_at`, stored in UTC.
- Soft delete: none in P1; rows are retained 12 months, then archived.
- Foreign keys: `<table>_id`, on delete restrict by default.
- Money: integer minor units (IDR has no minor unit in practice, so store whole rupiah).
- Enums: lookup-free text with a check constraint, for simple migrations.

## 3. ERD

```mermaid
erDiagram
  MARKET_DAY ||--o{ ORDER : contains
  MARKET_DAY {
    uuid id PK
    date selling_date
    timestamptz created_at
    timestamptz updated_at
  }
  ORDER {
    uuid id PK
    uuid market_day_id FK
    text customer_name
    text item
    text pickup_slot
    int quantity
    int unit_price
    text status
    timestamptz client_updated_at
    timestamptz created_at
    timestamptz updated_at
  }
```

- Entities: a market day holds many orders; an order belongs to exactly one day.

## 4. Tables / data dictionary

### market_days
- **Purpose:** one row per market day, so totals and pickups group by day.
- Columns:

| Column | Type | Null | Default | Constraint | Meaning | PII |
|---|---|---|---|---|---|---|
| id | uuid | no | gen | PK | Row identity | no |
| selling_date | date | no | - | unique | Calendar day of the market | no |
| created_at | timestamptz | no | now | - | Row creation time, UTC | no |
| updated_at | timestamptz | no | now | - | Row update time, UTC | no |

### orders
- **Purpose:** one order a customer collects on a market day.
- Columns:

| Column | Type | Null | Default | Constraint | Meaning | PII |
|---|---|---|---|---|---|---|
| id | uuid | no | gen | PK | Row identity | no |
| market_day_id | uuid | no | - | FK market_days | Day the order is collected | no |
| customer_name | text | no | - | - | Name the baker calls out | yes |
| item | text | no | - | - | Product ordered | no |
| pickup_slot | text | no | - | format HH:MM | Local pickup slot, 24-hour | no |
| quantity | int | no | 1 | check > 0 | Units ordered | no |
| unit_price | int | no | - | check >= 0 | Rupiah per unit at creation time | no |
| status | text | no | 'unpaid' | check in (unpaid, paid) | Payment state | no |
| client_updated_at | timestamptz | no | now | - | Client clock at the last local edit, used for conflict resolution | no |
| created_at | timestamptz | no | now | - | Row creation time, UTC | no |
| updated_at | timestamptz | no | now | - | Row update time, UTC | no |

## 5. Enums & lookup values
| Field | Allowed values | Meaning of each | Set by |
|---|---|---|---|
| orders.status | unpaid / paid | money still owed / settled | baker via the client |

## 6. Relationships & referential actions
| From | To | Cardinality | On delete | On update |
|---|---|---|---|---|
| orders.market_day_id | market_days.id | N-1 | restrict | cascade |

## 7. Constraints & indexes
| Table | Constraint / Index | Columns | Why |
|---|---|---|---|
| orders | index | (market_day_id, status) | day total and unpaid list |
| market_days | unique | (selling_date) | one row per market day |

## 8. Normalization & denormalization decisions
- Normal form target: 3NF.
- Deliberate denormalization: `unit_price` captured from the add-order form (FR4) so
  history is stable.
- Trade-off: a price correction needs a new order, never an edit.

## 9. Data classification, retention & compliance
| Table / column | Classification | Holds personal data? | Retention | Deletion |
|---|---|---|---|---|
| orders.customer_name | PII | yes | 12 months | hard delete on request |

- Regulatory: none beyond PII handling in the TRD.
- Backup & recovery: nightly dump, 7-day retention, restore tested monthly.

## 10. Traceability
| Table | User story / rule (PRD) | Notes |
|---|---|---|
| market_days | US1, US3 | groups orders per market day |
| orders | US1, US2, US3, REQ-PRICE-001 | slot, status, total, and price snapshot |

## 11. Migrations & versioning
- Tool: node-pg-migrate.
- Latest migration: 0002_add_pickup_slot - rollback by a down migration.
- Base migration: 0001_init remains unchanged.
- Destructive-change policy: expand-then-contract.

## 12. Freshness & change log
| Version | Date | Author | Change |
|---|---|---|---|
| v0.1 | 2026-03-12 | Engineering lead | Initial model |
| v0.2 | 2026-03-12 | Engineering lead | Add pickup slot and defer customer phone |

- Last updated: 2026-03-12 - Schema version: 0002

## 13. Open questions

No open questions.

RESOLVED: customer_phone is deferred beyond P1. Pickup slot is one local time in
HH:MM 24-hour format; ranges are out of scope in P1.

## 14. Links
- Upstream: [TRD.md](TRD.md) - [PRD.md](PRD.md)
