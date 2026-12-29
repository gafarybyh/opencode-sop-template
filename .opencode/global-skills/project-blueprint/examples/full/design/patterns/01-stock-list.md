---
feature: stock-list
status: draft
design-contract: DESIGN.md
app-flow: APP_FLOW.md
viewports: compact=360px; narrow=320px; mobile=390px; desktop=1440px
states: loading; empty; ready; error; sync-pending
---

# 01 - Stock list UI Contract

## 1. User decision
- User: home baker at a market stall.
- Context of use: phone in one hand, daylight, frequent interruptions.
- Primary decision: which orders are still unpaid and what is owed.
- Primary action: add an order or flip one to paid.
- Upstream: US1, US2, US3, FR1, FR2, FR3, FR4.

## 2. Content priority
1. Status and amount per order.
2. Customer name and pickup slot.
3. Item and quantity.

## 3. Layout contract
- Desktop/page layout: single column, maximum 720px, total bar above the list.
- Component-container behavior: rows follow the container width, not the viewport.
- Mobile/small-container behavior: total bar sticks to the top; rows keep status on
  the leading edge.
- Render matrix: frontmatter `viewports` is canonical; do not restate values here.
- Above-the-fold requirement: at least five rows visible at 390px.
- Overflow and long-content behavior: names wrap to two lines, then truncate with the
  full value available to assistive technology.
- DOM and keyboard order: total bar, then rows, then the add action.
- Add order form: one labeled column; the save action follows all fields.
- Screen-level add/save actions sit in the lower half at 360px; row status toggles
  stay beside their rows.

## 4. Component plan
- Reuse: button, row, and input patterns from DESIGN.md Sec. 4.
- Composition: row plus a status toggle in a list, and a single-column add form.
- Proposed new component: none.
- Forbidden substitutions: no modal for the status change, no card grid.

## 5. State contract
- Behavior source: [APP_FLOW.md](../../APP_FLOW.md) Sec. 7 and Sec. 8.
- State checklists: `states` lists the shared state names only; APP_FLOW Sec. 8 is
  the render checklist because it maps every state per screen (Add order: blank form,
  saving, inline field errors, returns to the list, offline save notice). Render every
  cell of that table, not just the frontmatter names.
- Visual treatment: unpaid rows carry the accent; paid rows are muted with the word
  paid; sync pending adds a badge without changing status text.
- Dynamic announcements and focus movement: the status change announces once through
  a polite live region; focus stays on the toggle.

## 6. Content contract
- Realistic sample data: twenty orders, three paid, Indonesian names and items.
- Long text and edge-case data: a 40-character name, quantity 99, amount 1.250.000.
- Empty/error copy: approved by the product lead in the copy sheet.
- Localization, RTL, and formats: Indonesian and English copy; IDR grouping; RTL out
  of scope in P1.
- Placeholder or invented production content is not acceptable evidence.

## 7. Accessibility contract
- Semantic structure: one heading, a list of rows, native toggle buttons.
- Keyboard path and visible focus: tab reaches every toggle; focus ring at 3:1.
- Labels, instructions, and errors: each toggle has an accessible name with the
  customer and the current status.
- Contrast and non-color state cues: paid is written as text as well as muted.
- Reflow, zoom, target size, and text scaling: holds at 320px and 200% zoom; targets
  44px minimum.
- Reduced motion and forced colors: transition removed; forced-colors keeps a border.
- Manual assistive-technology checks: keyboard and one screen reader, owned by the
  engineering lead.

## 8. Acceptance criteria
- [ ] Unpaid rows are distinguishable from paid rows without colour.
- [ ] The total updates after a toggle without a page reload.
- [ ] Compact, mobile, narrow, and desktop render without horizontal scrolling.
- [ ] Every state APP_FLOW Sec. 8 assigns to Order list and to Add order is reachable
  from the seeded demo data.
- [ ] Keyboard-only toggle works, and focus stays visible.
- [ ] A valid new order appears as unpaid and updates the total by quantity x price.
- [ ] Pickup slot accepts valid HH:MM values; invalid submit focuses the first error.
- [ ] Indonesian and English render in current Chrome, Safari, and Firefox.
- [ ] Verify passes: `npm test -- stock-list` -> all tests pass.
- [ ] A duplicate customer, item, and slot warns with the existing row and allows
  keep or discard.

## 9. Required evidence
| Acceptance ID | Viewport / state | Command or manual check | Required artifact |
|---|---|---|---|
| AC1-AC2 | compact=360px and mobile=390px; ready | render seeded day, check at least five rows above the fold at 390px, check paid and unpaid rows read differently without colour, and toggle one row | evidence/01-stock-list-mobile-ready.png |
| AC3 | compact=360px, mobile=390px, narrow=320px, and desktop=1440px; ready | render each width and check for horizontal overflow | evidence/01-stock-list-viewports.png (one capture per width) |
| AC4 | mobile=390px; ready, empty, loading, error, sync-pending | render all five states from the demo switch | evidence/01-stock-list-states.png |
| AC5 | mobile=390px; ready | keyboard-only toggle, focus, and one screen-reader pass | evidence/01-stock-list-keyboard-screen-reader.md |
| AC6-AC7 | mobile=390px; ready, loading, error, sync-pending | submit valid, invalid, delayed, and offline orders | evidence/01-stock-list-add-order-states.png |
| AC8 | mobile=390px and desktop=1440px; ready | render Indonesian and English in current Chrome, Safari, and Firefox | evidence/01-stock-list-locales-browsers.md |
| AC9 | mobile=390px; ready | npm test -- stock-list | evidence/01-stock-list-test.log |
| AC10 | mobile=390px; sync-pending | submit the same order twice and check the warning and keep/discard choice | evidence/01-stock-list-duplicate-warning.png |

- Record automated and manual results separately.
- Record remaining deviations and their approver.

## 10. References
| Reference | Take from it | Do not copy | Approval / link |
|---|---|---|---|
| Paper market ledger | row density and column order | typography and paper texture | design lead |
| Parcel tracking list | status prominence | brand colour and icon set | design lead |

## 11. Open questions

No open questions.

RESOLVED: pickup slot is one local time in HH:MM 24-hour format; ranges are out of
scope in P1.

## 12. Links
- Design: [DESIGN.md](../../DESIGN.md) - Flow: [APP_FLOW.md](../../APP_FLOW.md)
- Feature: [implementation spec](../../implementations/01-stock-list.md)
