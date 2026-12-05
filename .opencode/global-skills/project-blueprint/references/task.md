# Per-Task File

One file per task, under `docs/implementations/tasks/<feature>/TNN-<slug>.md`. A task
is one unit of work with a single verify. Keep <= 100 lines; if bigger, it is two
tasks.

Write to `docs/implementations/tasks/<feature>/TNN-<slug>.md`.

## Frontmatter (required)

```yaml
---
id: TNN
feature: <slug>
status: todo            # todo | doing | blocked | done
depends-on: []          # task ids this needs first
owner: <name or TBD>
estimate: <e.g. 4h or TBD>
verify: <command that proves done>
---
```

---

# TNN - <Task title>

## 1. Goal
<The one thing this task achieves.>

## 2. Context
- Why: <link the feature requirement this serves; reuse its ID or stable link>
- Preconditions: <what must be true before starting>
- Contract / integration owner, if applicable: <link to agreed contract; owner>

## 3. Steps
1. <...>
2. <...>

## 4. Files touched
- create: <paths>
- modify: <paths>

## 5. Acceptance / Done when
Conditions that can fail - a tester accepts or rejects without asking the author.
- [ ] <falsifiable condition>
- [ ] Verify passes: `<command>` -> expected <result>

## 6. Evidence
- Map acceptance/requirement ID or stable link -> changed code -> check and result
  -> artifact. Record the risk level, runner and coverage, plus any invalidated
  or remaining check. A status or ticked box is not proof.

## 7. Depends on / blocks
- Depends on: <task ids>
- Blocks: <task ids>

## 8. Notes & risks
- <...>

## 9. Links
- Feature (two levels up): [../../NN-<feature>.md](../../NN-<feature>.md)
- Root docs sit three levels up from here: `../../../PRD.md`, `../../../TRD.md`,
  `../../../APP_FLOW.md`, `../../../DESIGN_BRIEF.md`, `../../../BACKEND_SCHEMA.md`.
