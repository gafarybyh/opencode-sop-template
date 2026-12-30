# Kedai Roti Pre-order - Design Contract

## 0. Header
| Field | Value |
|---|---|
| Project | Kedai Roti pre-order list |
| Owner | Design lead |
| Approver | Product lead |
| Status | draft |
| Last updated | 2026-03-12 - Version v0.2 |
| Related | [DESIGN_BRIEF.md](DESIGN_BRIEF.md) - [TRD.md](TRD.md) |

## 1. Art direction and design principles
Direction: a paper market ledger the baker reads one-handed in daylight.
Register: restrained.
Success signal: a reviewer can name the order status and the total from a
blurred screenshot, and the page shows no element the ledger idea does not explain.

| Decision | Chosen direction | Rationale |
|---|---|---|
| Composition | Single column of rows; status at the row head; total pinned low | the stall is used one-handed while standing |
| Typography voice | One system face, two weights, sentence case | speed of scanning beats expression here |
| Colour direction | Paper white, ink grey, one warm accent for unpaid only | daylight legibility; accent stays meaningful |
| Shape, surface, elevation | 8px radius, 1px border, no shadow | flat surfaces read faster and print cheaply |
| Iconography, illustration | None; the status word carries state | no icon set survives the daylight constraint |
| Distinctive element | The margin tally column beside every row | like a market ledger, counts sit in the margin |

| Principle | Observable rule | Counterexample |
|---|---|---|
| Status first | Unpaid rows carry the only strong accent; paid rows are muted | every row tinted, so status reads as decoration |
| One-hand use | Screen-level primary actions sit in the lower half at 360px; row toggles stay beside their rows | save button pinned to the top bar |
| Legible in daylight | Body text at least 16px with 4.5:1 contrast or better | 12px grey secondary text for the amount |

## 2. Authoritative sources
| Artifact | Authoritative path or link | Owner |
|---|---|---|
| Tokens | design/tokens.json (created by the first UI task) | Design lead |
| Components | src/components/ui (created by the first UI task) | Engineering lead |
| Page patterns | design/patterns/01-stock-list.md | Design lead |
| Brand assets | none in P1 | Product lead |
| Browser support | current Chrome, Safari, Firefox | Engineering lead |

## 3. Visual rules
### Typography
- One family, system stack; roles: heading 20/600, body 16/400, amount 18/600.
- Amounts and totals use tabular figures so a column does not shift.
- No display font on this screen.
- Type scales with browser zoom; no fixed heights on text containers.

### Color
- One accent for unpaid and destructive actions; muted greys for paid rows.
- Text and focus contrast meet 4.5:1 and 3:1 for boundaries.
- Status never relies on color alone: paid rows also carry the word paid.
- Dark mode: N/A in P1, recorded as a decision in Sec. 10.
- Forced-colors preserves borders and text state cues.

### Spacing, shape, and elevation
- 4px spacing scale; radius 8px on cards and inputs; no shadow on rows.
- New values require the exception process in Sec. 8.

### Layout and responsive behavior
- Page layout is a single column with a sticky total bar on small containers.
- Component adaptation follows container width, not device names.
- Dynamic viewport units where the mobile browser bar changes height.
- Media space reserved with aspect ratio to prevent layout shift.
- Overflow is fixed at the source; line limits and accessible full-text fallbacks are
  declared by the feature contract.

### Motion
- 120ms ease-out for the status change only.
- Reduced motion removes the transition; the state change stays visible in text.

## 4. Component selection
| Need | Approved component or pattern | Use when | Source |
|---|---|---|---|
| Primary action | Button, filled | one per screen | src/components/ui/button |
| Order row | Row with status toggle | list of orders | design/patterns/01-stock-list.md |
| Money input | Input with numeric keypad | price entry | src/components/ui/input |

- Reuse before composing a new component; a new component needs a documented gap
  and the design lead as owner.

## 5. Interaction and accessibility
- Native HTML first: buttons are buttons, the list is a list, the form is a form.
- Keyboard: tab order follows visual order; `:focus-visible` ring at 3:1.
- Labels are persistent; errors are associated with `aria-describedby`.
- Dynamic updates announce through one polite live region.
- Touch targets at least 44px; reflow holds at 320px without horizontal scroll.
- Forms validate on blur and submit, clear the error on input, and move focus to the
  first invalid field.
- Manual keyboard and screen-reader pass is owned by the engineering lead.

## 6. Modern web guidance
| Capability | Guide ID | Retrieved | Applied rule or fallback | Exception / owner |
|---|---|---|---|---|
| Container-driven layout | web-guidance/container-queries | 2026-03-12 | container queries for the total bar | none |
| Viewport height | web-guidance/dynamic-viewport-units | 2026-03-12 | dvh for the sticky bar | none |
| Form validation | web-guidance/constraint-validation | 2026-03-12 | native constraints plus inline errors | none |

- Browser support policy: current Chrome, Safari, Firefox.
- Guidance is re-searched at implementation start for each changed capability.
- If the guidance skill is unavailable, record the limitation and the project
  standard used instead.

## 7. Project-specific anti-patterns
| Pattern | Why it conflicts with this product | Approved exception |
|---|---|---|
| Modal dialog for adding an order | interrupts a one-hand flow at a stall | none |
| Chart or summary card above the list | hides the rows the baker needs | none |
| Colour-only paid marker | unreadable in daylight and for colour-blind bakers | none |

## 8. Exception process
- Propose: any implementer, with the gap and the affected component.
- Approve: design lead, or the product lead for brand-level changes.
- Record: in Sec. 7 of this document with the rationale and date.
- An implementation agent cannot approve its own exception.

## 9. Verification handoff
- Rules live in the skill reference `references/ui-verification.md`; feature and task
  docs link their acceptance and evidence rows.
- Each new UI feature links a contract under `design/patterns/`.
- Blueprint phase defines required evidence; implementation supplies it.

## 10. Open questions

No open questions.

RESOLVED: dark mode is deferred beyond P1. Forced-colors keeps borders and text state
cues.

## 11. Links
- Direction: [DESIGN_BRIEF.md](DESIGN_BRIEF.md) - Flow: [APP_FLOW.md](APP_FLOW.md)
- Technical constraints: [TRD.md](TRD.md) - Plan: [IMPLEMENTATION_PLAN.md](IMPLEMENTATION_PLAN.md)
- Feature contract: [01-stock-list](design/patterns/01-stock-list.md)
