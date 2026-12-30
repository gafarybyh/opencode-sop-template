# Kedai Roti Pre-order - Design Brief

## 0. Header
| Field | Value |
|---|---|
| Project | Kedai Roti pre-order list |
| Owner / requester | Product lead |
| Designer | Design lead |
| Approver (decision-maker) | Product lead |
| Status | draft |
| Last updated | 2026-03-12 - Version v0.2 |
| Related | [PRD.md](PRD.md) - [APP_FLOW.md](APP_FLOW.md) |

## 1. Background & context

Home bakers sell at weekend markets and take orders over chat. The list exists only
in memory and in the chat thread. This release gives one screen that answers "who
still owes me and what do they collect".

## 2. Problem statement

At a stall, the baker is interrupted every minute and works one-handed. A list that
hides the money owed, or that needs precise tapping, produces double marking and a
handed-over unpaid order.

## 3. Objective & success metric
- Objective (one): make the unpaid state impossible to miss at a glance.
- Measure: missed pickups per market day from 4 to 1 (see [PRD.md](PRD.md) Sec. 3).

## 4. Target audience
- **Home baker** - phone-first, gloved hands, daylight readability, low tolerance for
  nested menus.

## 5. Scope & constraints
- In scope: order list, add order form, status toggle, unpaid day total.
- Out of scope: customer pages, receipts, settings.
- Constraints:
  - Technical: usable at 360px width, 3G network, offline tolerant.
  - Business: menu management and price editing are out of scope in P1.
  - Timeline: concept by 2026-04-10, final by 2026-05-01.
- Accessibility standard: WCAG 2.2 AA, 44px minimum touch targets.
- Localization: Indonesian and English; IDR amounts.

## 6. Competitive & market context (optional)
- Market chat threads show orders without status; spreadsheet apps need typing with
  two hands. The gap is a one-hand, status-first list.

## 7. Brand assets & existing system (optional)
- No design system exists yet; this brief approves creating root `DESIGN.md` with
  tokens owned by the design lead.

## 8. Art direction

| Decision | Chosen direction | Why it fits this product |
|---|---|---|
| Register | restrained | the stall is a utility list read in direct sun |
| Visual concept | a paper market ledger, one row per order | bakers already trust a ledger; it needs no legend |
| Composition | single column, status at row head, total pinned low | one-handed use while standing |
| Typography voice | one system face, two weights, sentence case | scanning speed matters more than expression |
| Colour direction | paper white, ink grey, one warm accent for unpaid | daylight contrast; accent stays meaningful |
| Shape, surface, elevation | 8px radius, 1px border, no shadow | flat surfaces read faster and print cheaply |
| Iconography, illustration | none; the status word carries state | an icon set would not survive the sun |
| Distinctive element | the margin tally column beside every row | counts sit in the margin, like a ledger |

- Mood: calm, legible, status-first, unornamented - each row above carries it.
- References: a paper market ledger (row density, tally column), a parcel tracking
  list (status prominence). Take density and status hierarchy; copy neither brand
  nor layout.
- Anti-references: dashboard tiles with charts; gradient hero headers.
- Visual anti-patterns: colour-only paid marker; chart or summary card above the
  list. Root DESIGN.md Sec. 7 owns the table.

## 9. Deliverables & formats
- One screen layout with states, token set as JSON, and annotated reference.
- Downstream: root [DESIGN.md](DESIGN.md) and the feature contract under
  `design/patterns/`; their rules are not duplicated here.

## 10. Technology & platform constraints (optional)
- Target platform: web, design target 360px to 1440px; 320px reflow floor per PRD.
- Performance budget: LCP < 2.5 s on 3G; no blocking webfont.

## 11. Stakeholders, approver & decision-maker
| Role | Name |
|---|---|
| Approver (final sign-off) | Product lead |
| Reviewers | Engineering lead, one home baker |
| Informed | Market operations |

## 12. Feedback & approval rules
- Feedback channel: one shared thread, async.
- Review rounds: maximum two rounds, then the approver decides.
- Sign-off criteria: approver accepts the states and the accessibility notes.

## 13. Budget & timeline
- Effort: 5 design days.
- Milestones: concept 2026-04-10, review 2026-04-17, final 2026-05-01.

## 14. Open questions

No open questions.

RESOLVED: dark mode is deferred beyond P1.

## 15. Links
- Upstream: [PRD.md](PRD.md) - Flow: [APP_FLOW.md](APP_FLOW.md)
- Downstream: [DESIGN.md](DESIGN.md) - [01-stock-list contract](design/patterns/01-stock-list.md)
