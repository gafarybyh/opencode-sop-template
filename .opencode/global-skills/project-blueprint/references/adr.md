# Architecture Decision Record (ADR)

One file per decision, under `docs/decisions/ADR-NNN-<slug>.md`. An ADR is a
permanent record of a choice that was hard to reverse, not a description of the
current architecture. It is written when the decision is made and never edited
after acceptance; a later change creates a new ADR that supersedes it.

**Why it exists.** A TRD states the chosen design. It cannot preserve the
alternatives that were rejected, the constraints that forced the choice, or the
cost that comes with it. Six months later that context is gone. The ADR keeps it
in one page.

**When to write one.**
- The choice is expensive to reverse or touches more than one team.
- The choice sets a constraint others must follow (data store, auth model,
  payment provider, hosting, messaging, API style).
- The choice has a real trade-off a reviewer would challenge.
- The choice is a security, privacy, or compliance boundary.
- A later reader would otherwise ask "why is it done this way?".

**When not to write one.** A reversible local choice, a naming preference, or a
detail a code comment already explains. Writing an ADR for everything turns the
log into noise.

**Boundaries (do not duplicate).**
- **TRD** owns the current technical design and links the ADRs that shaped it.
- **ADR (here)** owns the decision, its context, and its consequences at the
  moment it was made. It does not restate the current schema or API.
- **IMPLEMENTATION_PLAN** owns execution order. The ADR does not schedule work.
- **BACKEND_SCHEMA / API contract** own the current structure. A migration that
  changes structure without a matching schema update is still a review question.

Write to `docs/decisions/ADR-NNN-<slug>.md`.

---

---
id: ADR-NNN
title: <short noun phrase>
status: proposed        # proposed | accepted | rejected | deprecated | superseded
date: <YYYY-MM-DD>
deciders: <names or roles>
supersedes: []          # ADR ids this replaces
superseded-by: []       # required when status is superseded
related: []             # ADR ids, requirement ids, or doc links
---

# ADR-NNN - <Short decision title>

## Context

The forces at play, written as neutral facts: technical constraints, deadlines,
team skills, cost, legal or privacy limits, and the system's current state. If
two forces pull against each other, say so. Do not argue for the answer here.

- Constraint: <...>
- Constraint: <...>
- Current state: <...>

## Decision

What we will do, in full sentences and the active voice: "We will ...". One
decision per ADR. If two decisions are entangled, split them.

We will <the choice>.

## Consequences

What becomes easier and harder after this decision. Include the negative and
neutral consequences, not only the benefits.

**Positive**
- <...>

**Negative**
- <...>

**Neutral**
- <...>

## Alternatives considered

| Alternative | Why rejected |
|---|---|
| <option> | <reason tied to the context, not taste> |
| <option> | <reason> |

## Status history

| Date | Status | By | Note |
|---|---|---|---|
| <date> | proposed | <name> | <...> |
| <date> | accepted | <name> | <...> |

## Links

- TRD decision: [TRD.md](../TRD.md) Sec. <n>
- Superseded by: <ADR-NNN link or none>
- Related: <PRD / schema / plan link>

---

## Rules

- **Immutable after acceptance.** Fix a typo; never rewrite the decision. A
  changed decision gets a new ADR and the old one moves to `superseded` with a
  `superseded-by` link.
- **One decision per file.** A file with two decisions cannot be superseded
  cleanly.
- **Consequences are mandatory.** A record with only benefits is an
  announcement, not a decision record.
- **Name the deciders.** "The team" is not an accountable decider.
- **Link, do not copy.** The TRD links the ADR; the ADR links the current design.
