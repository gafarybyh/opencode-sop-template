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
- Ready when: acceptance, dependency, test level, and evidence artifact are agreed,
  and no BLOCKING question is open.
- Contract / integration owner, if applicable: <link to agreed contract; owner>
- UI contract / pattern: <link the applicable feature UI contract or existing
  approved pattern for UI work; otherwise N/A>

## 3. Steps
1. <...>
2. <...>
3. For UI work, inspect authoritative tokens/components and the applicable
   feature UI contract or existing approved pattern. Inspect root `DESIGN.md`
   when present or required by a `ui: true` feature; task-only small changes
   record their delta and current capability-specific `modern-web-guidance`
   results in this task instead of creating a minimal root document.
4. Confirm the test level from the TRD test strategy (Sec. 10) and the evidence
   artifact this task must produce before editing.
5. List reused components and proposed exceptions before editing; do not implement
   an unapproved exception.
6. Render every declared viewport/state and capture the required evidence.

## 4. Files touched
- create: <paths>
- modify: <paths>

## 5. Acceptance / Done when
Conditions that can fail - a tester accepts or rejects without asking the author.
- [ ] <falsifiable condition>
- [ ] Verify passes: `<command>` -> expected <result>
- [ ] For UI work, every applicable hard gate in `references/ui-verification.md`
   passes or has an explicitly accepted waiver.

## 6. Evidence
- Map acceptance/requirement ID or stable link -> changed code -> check and result
  -> artifact. Record the risk level, runner and coverage, plus any invalidated
  or remaining check. A status or ticked box is not proof.
- For UI work, attach declared viewport/state screenshots, command results, manual
  keyboard/visual checks, independent review findings, and remaining deviations.

## 7. Depends on / blocks
- Depends on: <task ids>
- Blocks: <task ids>

## 8. Notes & risks
- <...>

## 9. Links
- Feature (two levels up): [../../NN-<feature>.md](../../NN-<feature>.md)
- Root docs sit three levels up from here: `../../../PRD.md`, `../../../TRD.md`,
  `../../../APP_FLOW.md`, `../../../DESIGN_BRIEF.md`, `../../../DESIGN.md`,
  `../../../BACKEND_SCHEMA.md`, `../../../GLOSSARY.md`.
- UI contract: `../../../design/patterns/NN-<feature>.md` when ui: true.
- Decisions: `../../../decisions/` when this task implements an ADR.
