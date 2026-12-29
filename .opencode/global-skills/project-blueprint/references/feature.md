# Per-Feature Spec

One file per feature, under `docs/implementations/NN-<feature>.md`. Owns the
feature's scope, traceability, acceptance, and its task index. Task detail goes in
task files, not here. Target <= 200 lines; past that, the feature is probably two
features.

Write to `docs/implementations/NN-<feature>.md`.

## Frontmatter (required)

Seven keys are required for every feature: `feature`, `status`, `depends-on`,
`owner`, `priority`, `estimate`, and `ui`. `ui-contract` is also required when
`ui: true`.

```yaml
---
feature: <slug>
status: todo            # todo | doing | blocked | done
depends-on: []          # feature slugs this needs first
owner: <name or TBD>
priority: must | should | could
estimate: <e.g. 3d or TBD>
ui: false               # set true when rendered UI changes
ui-contract: []         # docs-root relative path; required when ui: true
---
```

---

# <NN> - <Feature name>

## 1. Goal
<What this feature delivers, observable, in one or two sentences.>

## 2. Scope
- In: <...>
- Out: <...>

## 3. Traceability
Every feature can explain what asked for it.
- PRD stories or requirements: <US1, REQ-AUTH-001, or a stable link>
- TRD requirements: <FR2, REQ-SESSION-001, or a stable link>
- Reuse the same IDs or stable links in tasks and acceptance evidence.
- Screens / flow: [APP_FLOW.md](../APP_FLOW.md) - <which flows>
- UI contract: <link design/patterns/NN-<feature>.md when ui: true; otherwise N/A>
- Tables: [BACKEND_SCHEMA.md](../BACKEND_SCHEMA.md) - <which tables>
- Decisions: <decisions/ADR-NNN-... when this feature depends on one; otherwise none>
- Terms: [GLOSSARY.md](../GLOSSARY.md) - <the canonical terms this feature uses>

## 4. Dependencies
- Needs (before): <feature / task / decision>
- Unblocks (after): <feature / task>

## 5. Tasks (index)
Status rolls up from each task file's frontmatter; do not hand-maintain it here.
| ID | Task | File | Status | Depends on | Owner |
|---|---|---|---|---|---|
| T01 | <...> | [tasks/<feature>/T01-<slug>.md](tasks/<feature>/T01-<slug>.md) | todo | - | <name> |
| T02 | <...> | [tasks/<feature>/T02-<slug>.md](tasks/<feature>/T02-<slug>.md) | todo | T01 | <name> |

## 6. Acceptance / DoD
- [ ] <testable, falsifiable condition>
- [ ] <...>
- [ ] When ui: true, the UI contract acceptance criteria and hard gate pass.

## 7. Verify
- <exact command(s) that close this feature>
- When ui: true, include declared viewport/state renders, automated checks, and
  manual keyboard/visual review evidence required by the UI contract.

## 8. Risks & notes
- <feature-specific risk or open issue, and how it is handled>

## 9. Links
- [IMPLEMENTATION_PLAN.md](../IMPLEMENTATION_PLAN.md) - [PRD.md](../PRD.md) - [TRD.md](../TRD.md) - [APP_FLOW.md](../APP_FLOW.md) - [BACKEND_SCHEMA.md](../BACKEND_SCHEMA.md)
- Terms: [GLOSSARY.md](../GLOSSARY.md) - Decisions: `../decisions/`
- Design: [DESIGN_BRIEF.md](../DESIGN_BRIEF.md) - [DESIGN.md](../DESIGN.md) - UI contract under `../design/patterns/` when ui: true
