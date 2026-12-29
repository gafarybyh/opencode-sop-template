---
id: ADR-001
title: Local-first order sync
status: accepted
date: 2026-03-10
deciders: Product lead, Engineering lead
supersedes: []
superseded-by: []
related: [TRD.md](../TRD.md), [BACKEND_SCHEMA.md](../BACKEND_SCHEMA.md)
---

# ADR-001 - Local-first order sync

## Context

The order list runs on a phone at a market stall where connectivity drops for minutes
at a time. A baker who cannot mark an order paid will hand it over unpaid, which is
the exact failure the product exists to prevent. The schema already stores a client
timestamp on each order.

Constraints: one maintainer, a two-month P1, no real-time collaboration in P1, and a
single baker per instance. The choice is hard to reverse because offline conflict
handling shapes the API, the schema, and the sync UI.

## Decision

The client writes to a local store first and syncs to the server in the background.
The server resolves conflicts by last write wins on `client_updated_at`, and a
conflict that changes the paid state is surfaced as a visible sync warning rather
than silently overwritten.

## Consequences

Positive:

- Marking paid works with no connection, so the stall never blocks on the network.
- One sync path for the list and the day total; no separate offline mode.

Negative:

- Two devices editing the same order can lose a change; the warning is the only cue.
- The API needs an idempotency key and a client timestamp on every write.
- Debugging a conflict needs both local and server logs.

Neutral:

- The schema keeps `client_updated_at`; a later real-time design can reuse it.

## Alternatives considered

| Alternative | Why rejected |
|---|---|
| Server-authoritative writes | Blocks marking paid when the connection drops. |
| Manual export and import | Two-step, error-prone at a stall, and no live total. |
| CRDT sync | Correct but too heavy for one maintainer and a two-month P1. |

## Status history

| Date | Status | By | Note |
|---|---|---|---|
| 2026-03-10 | proposed | Engineering lead | initial draft |
| 2026-03-11 | accepted | Product lead, Engineering lead | P1 scope confirmed |

## Links

- [TRD.md](../TRD.md) Sec. 6 and Sec. 12
- [BACKEND_SCHEMA.md](../BACKEND_SCHEMA.md) Sec. 5
- [PRD.md](../PRD.md) Sec. 9
