# Bakery Pre-order - Product requirements

Status: draft

## Goal and users

Home bakers who sell at weekend markets take orders over chat and lose track of
who ordered what. The first release gives them one order list per market day, with a
paid or unpaid status, that they can run from a phone.

- Evidence: 6 interviews with home bakers at two weekend markets (March 2026); 4
  reported a double-marked or handed-over unpaid order in the last month. Baseline:
  4 missed pickups and 5 double marks per market day. Validation: two-week paper
  tally, owner the baker, by 2026-04-15.
- Guardrail: order edit latency stays under 300 ms p95; an unpaid order is never
  silently shown as paid.

## Scope and acceptance

- **US1** (Must) As a home baker, I want to add an order with customer name, item,
  and pickup slot so that nothing is forgotten.
  - Acceptance: Given an empty order list, when I add an order with name, item, and
    slot, then it appears in that market day's list with status unpaid.
- **US2** (Must) As a home baker, I want to mark an order paid so that I know who
  still owes money.
  - Acceptance: Given an unpaid order, when I mark it paid, then the row shows paid
    and the unpaid total drops by that order amount.
- **US3** (Should) As a home baker, I want the unpaid total for a market day so
  that I can reconcile cash at the end.
  - Acceptance: Given a list with mixed statuses, when the list loads, then the
    unpaid total is shown once at the top.
- Out of scope: customer accounts, online payment, delivery routing, multi-user
  access.

## Constraints

- Web UI: responsive from 360px, usable one-handed on a phone. No desktop-only
  assumption.
- Data stays on the baker's device in this release; no server.

## Open questions

No open questions at this scope.
