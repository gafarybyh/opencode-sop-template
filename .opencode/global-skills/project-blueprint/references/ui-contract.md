# Per-Feature UI Contract

Owns the application of `docs/DESIGN.md` and `APP_FLOW.md` to one feature. Write
to `docs/design/patterns/NN-<feature>.md`. Keep it <= 200 lines; split the feature
if the contract keeps growing.

Frontmatter paths are relative to the docs root. `design-contract` must resolve
to `DESIGN.md` at that root. Use `app-flow: N/A` only when no flow document is
applicable and record the reason in Open questions.

This contract defines required evidence during blueprinting. It does not claim
that screenshots, tests, or approval already exist.

## Frontmatter (required)

```yaml
---
feature: <slug>
status: draft            # draft | in review | approved
design-contract: DESIGN.md
app-flow: APP_FLOW.md    # or N/A with a reason below
viewports: <name=size; name=size>  # canonical render matrix
states: <state-ref; state-ref>     # APP_FLOW references, not definitions
---
```

Optional, only for a canvas or 3D surface:

```yaml
canvas: true
canvas-question: <the question a 2D view cannot answer, one sentence>
canvas-fallback: <what renders without WebGL, and where the values live>
motion-policy: <static | interaction-only; what starts motion>
```

---

# <NN> - <Feature> UI Contract

## 1. User decision
- User: <role>.
- Context of use: <when and where the feature is used>.
- Primary decision: <the decision this screen must support>.
- Primary action: <the main action>.
- Upstream: <PRD/TRD IDs or stable links>.

## 2. Content priority
1. <most important information>.
2. <second priority>.
3. <supporting information>.

## 3. Layout contract
- Desktop/page layout: <rule or N/A reason>.
- Component-container behavior: <rule>.
- Mobile/small-container behavior: <rule>.
- Render matrix: frontmatter `viewports` is canonical; do not restate its values here.
- Above-the-fold requirement: <observable condition or N/A reason>.
- Overflow and long-content behavior: <rule>.
- DOM and keyboard order: <rule>.

## 4. Component plan
- Reuse: <approved component and pattern links>.
- Composition: <existing patterns to combine>.
- Proposed new component: <gap, owner, states, and reuse boundary, or none>.
- Forbidden substitutions: <project-specific rules>.

## 5. State contract
- Behavior source: <APP_FLOW section link or N/A reason>.
- State references: frontmatter `states` is the render checklist. APP_FLOW owns
  state names, behavior, and definitions; when APP_FLOW is not requested, the PRD
  `Flow and states` section owns them. Do not redefine them here.
- Visual treatment: <rule for each referenced state without duplicating behavior>.
- Loading, empty, error, success, partial, disabled, and focus states: <applicable rules>.
- Dynamic announcements and focus movement: <rule or N/A reason>.

## 6. Content contract
- Use canonical terms from [GLOSSARY.md](../../GLOSSARY.md); do not coin a synonym.
- Realistic sample data: <source or requirement>.
- Long text and edge-case data: <values to test>.
- Empty/error copy: <owner and requirements>.
- Localization, RTL, and formats: <rule or N/A reason>.
- Placeholder or invented production content is not acceptable evidence.

## 7. Accessibility contract
- Semantic structure: <landmarks, headings, lists, tables, native controls>.
- Keyboard path and visible focus: <rule>.
- Labels, instructions, and errors: <rule>.
- Contrast and non-color state cues: <rule>.
- Reflow, zoom, target size, and text scaling: <rule>.
- Reduced motion and forced colors: <rule or N/A reason>.
- Manual assistive-technology checks: <scope and owner>.

## 8. Acceptance criteria
Conditions that can fail without asking the author for interpretation.
- [ ] <falsifiable visual or interaction condition>.
- [ ] <falsifiable responsive condition>.
- [ ] <falsifiable state condition>.
- [ ] <falsifiable accessibility condition>.
- [ ] Verify passes: `<command>` -> expected <result>.

## 9. Required evidence
| Acceptance ID | Viewport / state | Command or manual check | Required artifact |
|---|---|---|---|
| <ID> | <viewport and state> | <check> | <screenshot/log/report path> |

The mechanical check requires at least one concrete row with exactly four columns
and a real artifact; N/A and placeholders fail. Replace every placeholder.
Blueprint rows define required evidence, not completed
results. Artifact location follows project policy; evidence is not a source of truth.
- Record automated and manual results separately.
- Record remaining deviations and their approver.

## 10. References
| Reference | Take from it | Do not copy | Approval / link |
|---|---|---|---|
| <reference> | <density, hierarchy, etc.> | <brand, assets, etc.> | <link> |

## 11. Open questions
| # | Question | Owner | Needed by | Reason if app-flow is N/A |
|---|---|---|---|---|
| Q1 | <...> | <name> | <date> | <...> |

## 12. Links
- Design: [DESIGN.md](../../DESIGN.md) - Flow: [APP_FLOW.md](../../APP_FLOW.md)
- Terms: [GLOSSARY.md](../../GLOSSARY.md)
- Feature: [implementation spec](../../implementations/NN-<feature>.md)

## 13. 3D or canvas plan   (required only when `canvas: true`)
- Question for 2D: <restate canvas-question>.
- Scene and data mapping: <what horizontal, depth, height, and colour each encode>.
- Camera and interaction: <start angle, orbit limits, keyboard controls>.
- Budget: <pinned library and size, draw calls, first-interactive target>.
- Fallback: <how canvas-fallback is reached, and what it shows>.
- Accessible mirror: <table or list location and keyboard path>.
- Motion: <motion-policy, plus the reduced-motion result>.
