# Design Brief Document

Owns the direction a designer needs to execute: the problem, the audience, one
measurable objective, scope and constraints, visual direction, deliverables, and
who approves. One to two pages. It is a direction document for the designer; it is
not a design system, and not a rulebook.

Optional: request it for a new identity, a rebrand, or when a designer outside the
build needs to approve direction. When it is absent, root `DESIGN.md` Sec. 1 records
the visual direction, approver, and success signal.

**Boundaries (do not duplicate).**
- **PRD** = what/why and the user stories. The DESIGN_BRIEF translates that into
  design intent; it does not restate requirements.
- **APP_FLOW** = behaviour and steps. The DESIGN_BRIEF covers look, feel, and
  visual intent - not the flow.
- **Root `DESIGN.md`** = the executable visual contract the UI build must obey.
  Actual token/component sources remain authoritative for their values and APIs.
  The BRIEF is an input to design; it does not replace or generate a parallel system.
- This is a brief, not a pixel spec. Keep it 1-2 pages; delete any optional section
  that would not change the design.

**One objective per brief.** "A brief with two goals gets a design that serves
neither." Pick the single decision this project forces, and the measure that proves
it worked.

Write to `docs/DESIGN_BRIEF.md`.

---

# <Project / Feature> - Design Brief

## 0. Header
| Field | Value |
|---|---|
| Project | <name> |
| Owner / requester | <name> |
| Designer | <name or TBD> |
| Approver (decision-maker) | <name> |
| Status | draft / in review / approved |
| Last updated | <date> - Version <v0.1> |
| Related | [PRD.md](PRD.md) - [APP_FLOW.md](APP_FLOW.md) |

## 1. Background & context
<The situation and why this project exists now, in a few lines. Link the PRD.>

## 2. Problem statement
<The user challenge the design must solve. No solution language - describe the
problem, not a chosen answer.>

## 3. Objective & success metric
- Objective (one): <the single decision/outcome this design drives>
- Measure: <how success is proven - e.g. "+15% signup completion (from 42%)">
- (If the PRD already defines metrics, link them instead of restating.)

## 4. Target audience
- **<Persona>** - <demographics, psychographics, what they need, context of use:
  device, environment, ability, language>. Link PRD personas rather than copy them.
  - Evidence: <finding ID in DISCOVERY.md or a direct source> or `TBD` with the
    validation plan.

## 5. Scope & constraints
- In scope: <screens / surfaces / deliverables>
- Out of scope (explicit): <what is deliberately excluded - naming it prevents more
  arguments than naming what is included>
- Constraints:
  - Technical: <e.g. must work on iOS 15+, 3G, 320px width>
  - Business: <e.g. cannot change pricing model; brand rules>
  - Timeline: <e.g. prototype by a date>
- Accessibility standard: <e.g. WCAG 2.2 AA, touch targets, contrast>
- Localization: <languages, RTL, formats>

## 6. Competitive & market context (optional)
- <What competitors do; where the gaps are. Prevents reinventing what already exists.>

## 7. Brand assets & existing system (optional)
- Logo, colours, typography, existing tokens/components to reuse: <links / paths>
- If the project already has a design system or root `DESIGN.md`, follow and link
  it; do not invent a parallel one. If none exists, record that decision explicitly.

## 8. Art direction
Set the visual identity before any screen layout. Every row is a decision with a
reason, not an adjective: a style word with no row that implements it is not a
direction. Keep the product's category in view; enterprise tools, storefronts, and
expressive marketing pages do not share one look.

| Decision | Chosen direction | Why it fits this product |
|---|---|---|
| Register | restrained (utility) / directed (expressive) | <...> |
| Visual concept | <one sentence: the idea a viewer reads from the screen> | <...> |
| Composition | <density, grid, alignment, rhythm> | <...> |
| Typography voice | <family class, weight contrast, case, scale ratio> | <...> |
| Colour direction | <palette logic, single accent role, default light or dark> | <...> |
| Shape, surface, elevation | <radius, border, shadow stance> | <...> |
| Iconography, illustration | <system and stroke, or none> | <...> |
| Distinctive element | <the one thing only this product has> | <...> |

- Mood: <the feel in 3-5 words, each backed by a row above>.
- References (2-3): <name or link - what to take from each (density, hierarchy,
  type pairing, spacing rhythm, navigation, component behaviour, data display)
  and what not to copy (brand, assets, exact layout). Never copy wholesale.>
- Anti-references: <what this product must not resemble, and why>.
- Visual anti-patterns for this product: <2+ patterns this direction forbids;
  root DESIGN.md Sec. 7 owns the table>.

Research is proportional: when the project already has an approved design system
or root `DESIGN.md`, reuse it, skip reference collection, and say so. Do not
collect references when the docs already settle the direction.

## 9. Deliverables & formats
- <Screens, components, design tokens, prototype, spec handoff - with format and
  spec (e.g. Figma file, token JSON, redlines)>
- For UI scope, name root `DESIGN.md` and applicable `design/patterns/` contracts
  as downstream deliverables; do not duplicate their rules in this brief.

## 10. Technology & platform constraints (optional)
- Target platforms and breakpoints: <web / iOS / Android; sizes>
- Performance budget the design must respect: <e.g. LCP < 2.5 s, image weight>

## 11. Stakeholders, approver & decision-maker
| Role | Name |
|---|---|
| Approver (final sign-off) | <name> |
| Reviewers | <names> |
| Informed | <names> |

## 12. Feedback & approval rules
- Feedback channel and cadence: <where, how often>
- Review rounds: <e.g. max 2 rounds, then decide>
- Sign-off criteria: <what "approved" means>

## 13. Budget & timeline
- Budget / effort: <range or TBD>
- Milestones: <concept - date - review - date - final - date>

## 14. Open questions
| # | Question | Owner | Needed by |
|---|---|---|---|
| Q1 | <...> | <name> | <date> |

## 15. Links
- Upstream: [PRD.md](PRD.md) - Flow: [APP_FLOW.md](APP_FLOW.md)
- Evidence: [DISCOVERY.md](DISCOVERY.md) - Terms: [GLOSSARY.md](GLOSSARY.md)
- Downstream: [DESIGN.md](DESIGN.md) - Feature UI contracts under `design/patterns/` (when UI is in scope)
