# App Flow Document

Owns how a user moves through the app: entry points, steps, decisions, error and
empty paths, screen states, and the data each step needs. Derives from the PRD and
TRD.

Optional: request it when the flow needs its own document, for example when another
agent will implement from it or the journey is long enough to outgrow a section.
When it is absent, the PRD `Flow and states` section owns screen and state names,
and a UI contract records `app-flow: N/A - PRD Flow and states owns them`.

**Boundaries (do not duplicate).**
- **PRD** = the user stories this flow satisfies. **APP_FLOW (here)** = how a user
  actually moves to complete one task.
- **TRD** = the technical request path ("data flow"). Here, "data per step" means
  what the *user* sees or enters.
- **DESIGN_BRIEF** = visual direction. This document is behaviour, not styling.
- **Root `DESIGN.md` / feature UI contract** = visual rules and their feature application.
  Link them; do not duplicate styling here.
- **BACKEND_SCHEMA** = where the data is stored. Link to it; do not redefine fields.
- **GLOSSARY** = the canonical word for a term. This document owns screen and state
  names; the glossary records the term and points here.

**One flow = one task, one persona, one outcome.** "New visitor completes signup"
is a flow; "users interact with the app" is not. Put the goal in the title so scope
creep is visible. For a large product, write one file per major flow under
`docs/flows/<area>.md`; never put the whole app in one diagram.

Write to `docs/APP_FLOW.md` (or `docs/flows/<area>.md`).

---

# <Project / Feature> - App Flow

## 0. Header
| Field | Value |
|---|---|
| Flow | <one-task title, e.g. "Guest completes checkout"> |
| Type | task flow / user flow / wireflow |
| Persona | <who> |
| Covers (PRD) | US1, US3 |
| Status | draft / in review / approved |
| Last updated | <date> - Version <v0.1> |

> Type: a **task flow** is linear (one path, no branching). A **user flow** adds
> decision points, alternate entry points, and error states. A **wireflow** adds a
> wireframe per screen. Pick the lightest type that answers the questions.

## 1. Goal & scope
- Goal (outcome): <what "done" means for the user, e.g. "order paid and confirmed">
- In scope: <screens / steps covered>
- Out of scope: <adjacent flows, with a link if they live elsewhere>

## 2. Preconditions & postconditions
- Preconditions: <state before the flow: logged in, cart non-empty, ...>
- Postconditions (success): <state after: order created, email sent, ...>
- Postconditions (abandon): <what is left behind and how it is recovered>

## 3. Entry points
| Entry point | Type | User context / intent | Landing screen |
|---|---|---|---|
| <e.g. paid ad> | deep link / ad / notification / direct / search | <first-time, needs trust> | <screen> |

> Different entry points carry different intent; the flow adapts rather than
> assuming one starting context.

## 4. Notation legend
Use four node types; a **screen is not a node** - one screen can hold an entry
point, several actions, and a decision.
- **Entry** - where a path starts.
- **Action** - what the user does (tap, submit, choose).
- **Decision** - a branch on a condition.
- **End-state** - success, failure, or exit.

## 5. Primary flow (happy path)
The shortest successful route from entry to goal. If it needs more than ~12 steps,
the task is too big - split the flow.
| # | Screen / state | User action | Advances via (hotspot) | Data shown / entered |
|---|---|---|---|---|
| 1 | <screen> | <action> | <button / link / swipe> | <fields, values> |
| 2 | <screen> | <action> | <...> | <...> |
| 3 | <end-state> | - | - | <confirmation> |

## 6. Decision points
- At step <n>, if <condition> -> <path A>; else -> <path B>.

## 7. Alternate & error paths
A flow that shows only the happy path hides its risks. Cover the edges:
| Trigger | Path | Recovery / next step |
|---|---|---|
| Payment fails | <...> | retry / fallback method |
| Empty result | <...> | empty state + next action |
| Validation error | <...> | inline error, keep input |
| Offline / timeout | <...> | retry, cache |
| Unauthorized / expired session | <...> | re-auth, return to step |
| Permission prompt (camera, location, notifications) | <...> | deny path + re-prompt |
| User abandons / returns later | <...> | save & resume |

## 8. Screen states
| Screen | Empty | Loading | Error | Success | Partial / permission |
|---|---|---|---|---|---|
| <name> | <...> | <...> | <...> | <...> | <...> |

For UI features, link the applicable `design/patterns/NN-<feature>.md` contract.
This table owns state names, behavior, and definitions; the contract frontmatter
only references them as a render checklist, while the contract owns visual
treatment and render evidence.

## 9. Data per step (what the user sees / enters)
| Step | Reads (source) | Writes / submits | Notes |
|---|---|---|---|
| 1 | <field - from BACKEND_SCHEMA> | <field> | <validation> |

## 10. Diagram
Draw the flow with **Mermaid** `flowchart TD` (stable type; renders natively on GitHub/VS Code). This is a **derived view** of the tables above - they own the facts; update the diagram in the same change, and if they differ the tables win.

```mermaid
flowchart TD
  A([Entry point]) --> B[Screen / action]
  B --> C{Decision?}
  C -->|yes| D[Next step]
  C -->|no| E[Error / alternate path]
  D --> F([Success end state])
```

- For a **wireflow** (wireframe per screen + hotspots) use images/links, one per screen - not Mermaid.

## 11. Accessibility & edge considerations
- Keyboard / screen-reader path through each step: <...>
- Reduced motion, slow network, small screen: <...>
- Copy for errors and empty states (plain language): <...>

## 12. Open questions
| # | Question | Owner | Needed by |
|---|---|---|---|
| Q1 | <...> | <name> | <date> |

## 13. Links
- Upstream: [PRD.md](PRD.md) - [TRD.md](TRD.md) - Data: [BACKEND_SCHEMA.md](BACKEND_SCHEMA.md)
- Terms: [GLOSSARY.md](GLOSSARY.md)
- Design: [DESIGN_BRIEF.md](DESIGN_BRIEF.md) - [DESIGN.md](DESIGN.md) - Feature UI contract under `design/patterns/` when applicable
