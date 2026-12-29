# Product Requirements Document (PRD)

Owns the problem, the users, what is built, and how success is measured - the
"what and why". Every other document derives from this one. Keep it
outcome-focused; leave technical decisions to the TRD.

When `APP_FLOW.md` is not requested, add a `Flow and states` section after
Sec. 6: the happy path in order, then each screen with the state names it can
show. That section then owns state names for any UI contract.

**Boundary with the TRD.** The PRD states product intent. Do not duplicate the
TRD: functional decomposition and *numeric* NFR targets (p95 latency, uptime) live
in `TRD.md`. Here, NFRs appear only as product constraints ("must meet WCAG 2.2 AA",
"EU data residency", "works offline"). Requirement detail rides on prioritised user
stories, not a second requirements table.

Write to `docs/PRD.md`.

---

# <Project / Feature> - Product Requirements

## 0. Header
| Field | Value |
|---|---|
| Status | draft / in review / approved |
| Owner | <name> |
| Reviewers | <names> |
| Last updated | <date> |
| Version | <v0.1> |

**Change log**
| Version | Date | Author | Change |
|---|---|---|---|
| v0.1 | <date> | <name> | Initial draft |

## 1. TL;DR
- <The change in one line.>
- <Who it is for and the outcome.>
- <The single most important metric.>

> Three to five bullets. If a reader stops here, they still know what and why.

## 2. Problem statement
<The user problem and its context in 2-4 sentences. Who hurts, and why now.>

> No solution language here. "Users need a dashboard" is a solution; "users cannot
> see yesterday's numbers without asking an analyst" is a problem.

- Evidence: <source, date, sample - a link to DISCOVERY.md or a one-line citation>.
  If there is no evidence yet, write `TBD` with the validation method, owner, and
  date. An unevidenced problem statement is a hypothesis, not a fact; label it so.

## 3. Goals & success metrics
| Goal | Metric | Baseline | Target | Guardrail (must not regress) | By when | How measured |
|---|---|---|---|---|---|---|
| <goal> | <metric> | <current or none (new)> | <number> | <metric and threshold, or none (new)> | <date> | <source> |

> Metrics must be measurable with a baseline and a target. "Improve UX" is not a
> metric; "+15% checkout completion (from 42%) within 30 days" is.
>
> A guardrail is a metric that must not get worse while the target improves (for
> example support contacts, p95 latency, refund rate, accessibility defects). A
> target without a guardrail invites Goodhart's law. A new product with no baseline
> writes `none (new)` and records how the first baseline will be captured.

## 4. Non-goals / out of scope
- <explicitly excluded - this prevents scope creep>
- <adjacent problem we are deliberately not solving now>

## 5. Users & personas
- **<Persona>** - <need, context, what they care about>.
  - Evidence: <finding ID in DISCOVERY.md, interview set, or observed data> or
    `TBD` with the validation plan.

## 6. User stories & acceptance criteria
Each story carries an ID, a priority, and testable acceptance. Requirement detail
lives here; the TRD does not repeat it. Keep existing IDs. For stable `REQ-*` IDs,
use the same bold bullet format (e.g. `- **REQ-AUTH-001** (Must) ...`) and cite
that ID downstream rather than defining it again.

- **US1** (Must) As a <role>, I want <capability> so that <outcome>.
  - Acceptance: Given <context>, when <action>, then <observable result>.
- **US2** (Should) <...>

> Priority: Must / Should / Could. Acceptance is Given/When/Then and must be
> testable without asking the author a question.

## 6a. Flow and states (only when APP_FLOW.md is absent)
- Happy path: <screen> -> <screen> -> <outcome>.
- Screens and states: `<screen>: ready, loading, empty, error`.

## 7. Non-functional constraints (product level)
State the expectation; the TRD turns it into a number.
- Accessibility: <e.g. WCAG 2.2 AA>
- Localization: <languages, RTL, formats>
- Data residency / privacy: <e.g. EU data stays in EU>
- Performance expectation: <e.g. feels instant on 3G> (target in TRD)
- Compatibility: <supported browsers, devices, OS versions>. For web, record
  responsive or explicitly approved desktop-only support. Only record a desktop
  minimum viewport width when agreed; missing policy keeps responsive QA.

## 8. Assumptions & dependencies
- Assumption: <...> (default if wrong: <...>)
- Dependency: <team / system / decision / external API>

## 9. Risks
| Risk | Likelihood | Impact | Mitigation |
|---|---|---|---|
| <business/product risk> | low/med/high | low/med/high | <...> |

> Product and business risks here; technical risks belong in the TRD.

## 10. Milestones / phasing
- <milestone / phase> - <date or exit condition>

## 11. Open questions
| # | Question | Owner | Needed by |
|---|---|---|---|
| Q1 | <...> | <name> | <date> |

## 12. Definition of done / release criteria
- [ ] <product-level condition: tests, docs, analytics, comms>
- [ ] <all Must stories meet their acceptance criteria>
- [ ] Every success metric is instrumented and has a named owner; every guardrail
      is monitored and has an alert or review cadence.
- [ ] Every persona and baseline claim cites evidence or carries a dated `TBD`
      validation plan.

## 13. Links
Include only links to relevant files that exist by the end of this run. Possible
companions: `DISCOVERY.md`, `GLOSSARY.md`, `TRD.md`, `APP_FLOW.md`,
`DESIGN_BRIEF.md`, `BACKEND_SCHEMA.md`, `IMPLEMENTATION_PLAN.md`, and `decisions/`.
Omit this section if there are none.

Canonical terms live in `GLOSSARY.md`; this document owns product meaning, the
glossary owns the word.
