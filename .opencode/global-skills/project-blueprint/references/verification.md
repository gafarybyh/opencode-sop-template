# Blueprint Verification (final gate)

A read-only pass over `docs/` **after** all requested files exist. This is the step
that catches the failures the writing pass misses: ghost IDs, a decision stated two
ways, a field a user story needs but the schema never stores, an invented metric.
Run it every time; a blueprint is not done until this gate passes.

- **Run it as an independent check.** Use a reviewer that did not write the docs.
  The author re-reading their own work is not verification. Without an independent
  reviewer the semantic gate reports `UNVERIFIED`, never PASS.
- **Output a table**: `Check | PASS / FAIL / WAIVED / N/A | Evidence`. Cite
  files, lines, or command output. `N/A` means the check does not apply to the
  agreed scope, not that a requested file or a required input is missing.
- **Fix or waive.** Fix every FAIL. If a FAIL is genuinely acceptable, record it as
  `WAIVED` with the user-accepted reason. Never report "done" while a check FAILs
  silently.
- **Mechanical checks first.** From the project root run
  `rtk python <skill-dir>/scripts/verify_blueprint.py docs --file PRD.md` for a
  PRD-only run. Repeat `--file` for every agreed Markdown output, including
  child specs and tasks. Unchanged companion docs may supply links and canonical
  IDs; do not sweep unrelated legacy docs into a scoped check. Omit `--file`
  only for an intentional whole-tree audit. Then score the seven dimensions in
  `references/review-rubric.md`; Sections 3-8 and 10 below are the detailed checks
  behind each dimension.
- **Apply checks by scope.** A compact PRD still needs usable scope, acceptance
  criteria, honest assumptions, and valid links. Mark plan structure, cross-doc
  coverage, schema coverage, and dependency checks N/A when those artifacts are
  neither requested nor required by the agreed scope. For selected/full runs,
  apply each check to the relevant requested outputs and their actual sources.
  A missing requested document is a failure, not N/A. When `APP_FLOW.md` or
  `DESIGN_BRIEF.md` is intentionally absent, its facts must appear in the declared
  fallback owner (PRD `Flow and states`, or `DESIGN.md` Sec. 1); mark its dedicated
  checks N/A and verify the fallback instead. For inherited names or ID
  formats outside the script's conventions, review traceability manually.

The script checks file presence (with `--file`), links to files, encoding, plan and
feature/task size, naming, frontmatter, header consistency, open BLOCKING markers in
the core and generated docs, UI contract metadata/sections, orphan UI contracts,
PRD guardrail and evidence lines, TRD `Verify by` and test strategy sections, API
contract fields, glossary structure, ADR structure, and US/FR/REQ/Q traceability.
It does not judge visual quality or semantics. Headings in link fragments, Mermaid,
and sections 3-8 and 10-11 stay manual.

---

## 1. Structure

- [ ] All requested documents exist at the required paths under `docs/`.
- [ ] `IMPLEMENTATION_PLAN.md` is an index - it holds no task list (target <= 1 page).
- [ ] One file per feature (`implementations/NN-<feature>.md`), one per task
      (`implementations/tasks/<feature>/TNN-<task>.md`); no task detail in a feature file.
- [ ] Every feature file has all 7 frontmatter keys: `feature, status, depends-on,
      owner, priority, estimate, ui`; `ui-contract` is required when `ui: true`.
- [ ] Every task file has all 7 frontmatter keys incl. a non-empty `verify`.
- [ ] Size limits: feature <= 200 lines, task <= 100 lines (past that, split).
- [ ] `GLOSSARY.md`, when present, has one table with `Term`, `Definition`, and
      `Source` columns; no term appears twice; every source link resolves.
- [ ] Every ADR under `decisions/` follows `ADR-NNN-<slug>.md`, carries `id`,
      `title`, `status`, `date`, and `deciders`, and has `Context`, `Decision`,
      and `Consequences` sections. An accepted ADR has named deciders; a
      superseded ADR names its replacement.
- [ ] `DISCOVERY.md`, when present, separates observation from inference and gives
      every finding an evidence source and a confidence level.
- [ ] Size limits: ADR <= 120 lines (warn), glossary <= 200 lines (warn),
      discovery <= 300 lines (warn). Past that, split by decision, domain, or study.

## 2. Mechanical

Most of this section is automated; run the script and read its report.

- [ ] **Encoding** - BOM rejected; invalid UTF-8 rejected; typographic punctuation
      (smart quotes, em/en dashes, arrows, box-drawing, ellipsis, emoji) rejected.
      Letters in any script are allowed: prose follows the user's language. Save
      UTF-8 without BOM.
- [ ] Every relative markdown link resolves to a real file. Link titles
      (`[x](TRD.md "title")`), `<angle>` targets, and percent-encoded spaces are
      accepted; links inside fenced code blocks are examples and are not checked.
- [ ] No dead `#anchor` - the script skips fragments, so check anchors by hand.
- [ ] `Last updated` / `Version` are consistent across the docs written in the same run
      (a split date set signals docs stitched from different sessions). The script
      warns when checked docs disagree.
- [ ] Feature and task files follow `implementations/NN-<feature>.md` and
      `implementations/tasks/<feature>/TNN-<task>.md`. The script warns on other names
      but still applies size and frontmatter checks, so a non-conforming file is never
      skipped silently.
- [ ] `IMPLEMENTATION_PLAN.md` stays an index (target <= 1 page, ~80 lines with tables).
- [ ] Every Mermaid block uses a stable type (`flowchart`, `sequenceDiagram`,
      `erDiagram`, `stateDiagram-v2`, `journey`) and is labelled a derived view.
- [ ] Generated UI contracts point to root `DESIGN.md`, not `design/DESIGN.md`.
- [ ] The PRD Sec. 3 metrics table has a `Guardrail` column and every row names a
      guardrail or `none (new)`; a target with no guardrail is an unmanaged metric.
- [ ] The PRD Sec. 2 problem statement carries an `Evidence` line; the compact PRD
      carries `Evidence` and `Guardrail` lines under `Goal and users`.
- [ ] Every FR row in TRD Sec. 3 has a `Verify by` cell with `test`, `inspection`,
      `analysis`, or `demonstration`, and a TRD with functional requirements has a
      numbered verification/test strategy section with a `Level` and `Gate` table.
- [ ] TRD Sec. 8 names the API error model, versioning, idempotency, and pagination
      policy, or marks an interface `N/A` with a reason.
- [ ] `GLOSSARY.md` and `decisions/` exist only when terms or hard-to-reverse
      decisions need an owner; no filler document is created.
- [ ] A feature with `ui: true` has a non-empty docs-root relative `ui-contract` path,
      and every pattern under `design/patterns/` is referenced by a checked feature
      (an unreferenced contract is a warning).
- [ ] UI contract frontmatter and required sections exist; viewports/states are concrete
      (a state is a short reference such as `loading` or `sync-pending`, never a
      phrase like "semua state penting", "all states", or `TBD`).
- [ ] A contract with `canvas: true` declares `canvas-question`, `canvas-fallback`,
      and `motion-policy` with concrete values, and carries a numbered 3D or canvas
      section.
- [ ] Implementation evidence existence is checked only during implementation review,
      not falsely required as proof during the blueprint phase.

## 3. ID traceability (the most common failure)

Ghost IDs are the single biggest defect: a downstream doc cites a user story or
functional requirement that the upstream doc never defines.

- [ ] **Every `USx` referenced anywhere exists in PRD Sec. 6.** List orphans
      (e.g. a schema/feature citing US9-US13 when the PRD stops at US8). A `USx` or
      `FRx` inside a fenced code block is an example, not a reference.
- [ ] **Every `FRx` referenced anywhere exists in TRD Sec. 3.** List orphans
      (e.g. a feature citing FR10 when the TRD stops at FR9).
- [ ] Every FR names a verification method in `Verify by`, and every Must FR maps
      to a test level in the TRD test strategy. An FR with no method is unverified.
- [ ] Requirement lint: one actor, one behavior, one outcome per row; no "and/or"
      bundle that the acceptance does not cover; no vague qualifier ("fast",
      "user-friendly", "etc."), no solution detail that belongs in the schema, and a
      priority on every row. Rewrite a failing row; do not waive it.
- [ ] Optional EARS form when prose hides the trigger: "When <trigger>, the <system>
      shall <response>." Use it for a conditional behavior; Given/When/Then
      acceptance is enough for an ordinary story.
- [ ] **Every stable `REQ-*` reference points to one canonical definition.** The
      verifier recognizes uppercase alphanumeric segments separated by hyphens
      (e.g. `REQ-AUTH-001`), defined in `PRD.md` or `TRD.md` as a bold bullet
      (`- **REQ-AUTH-001** ...`) or in the first cell of a table row
      (`| REQ-AUTH-001 | ...`, optionally bold or backticked). Fenced examples
      do not count. Once this convention is in use, missing or duplicate
      definitions for IDs in the checked files fail; `--file` still reads both
      source docs for definitions. Reuse an ID downstream; do not redefine it.
- [ ] **Manually verify inherited sources the script cannot read.** A
      `[REQ-MANUAL]` warning (stable IDs cited but no recognized definitions)
      is not a traceability pass. For each applicable ID or stable link in an
      inherited format, record the owning doc and heading/row and the citing
      feature/task and acceptance evidence. An absent or ambiguous source is
      a FAIL, not N/A. In mixed-format docs reconcile any orphan diagnostic
      against the actual source and fix the definition format or record a
      user-accepted waiver with that evidence.
- [ ] Each feature cites the applicable PRD stories and TRD requirements by ID
      or stable link. Confirm they match the feature's scope, and that tasks
      and acceptance evidence reuse those references.
- [ ] Where the artifacts are in scope, every **Must** story maps to at least
      one technical requirement and at least one feature/task. Every functional
      requirement maps back to a product story or requirement.

## 4. Single source of truth

The skill's core rule is "one source of truth per fact". Verify it, do not assume it.

- [ ] For each shared fact (status enum values, cart model, money format, auth method,
      session cookie name), grep every doc and confirm **one** canonical value; the
      other docs link to it instead of restating a different value.
- [ ] A decision made in the TRD (e.g. "client-side localStorage cart" vs "server cart")
      is **not contradicted** by the schema, a feature file, or a task. Flag any
      architecture decision that two documents implement differently.
- [ ] Enum/status values are identical everywhere they appear (e.g. `pending_payment`
      in PRD/TRD vs `Pending`/`pending` in schema/API is a FAIL until reconciled to one
      canonical spelling).
- [ ] Every shared domain term has one spelling. `GLOSSARY.md`, when present, is the
      only owner of the word; a document that uses an alias listed as forbidden is a
      FAIL, not a style note.
- [ ] An accepted ADR is not contradicted by the TRD, the schema, or a task. A
      changed decision appears as a new ADR that supersedes the old one; editing an
      accepted ADR's decision is a FAIL.

## 5. Data-model coverage

A story that needs data the schema cannot store is a silent break - the build will
stall or lose information.

- [ ] Every field a user story or app-flow step says the user **enters or sees** has a
      column or entity that stores it (e.g. guest checkout collecting name, email,
      phone, address requires those columns on `orders` or a customer table).
- [ ] Every entity/table named in a feature file exists in `BACKEND_SCHEMA.md`, and
      every schema table is claimed by some feature or the TRD.
- [ ] PII classification agrees: what the TRD Sec. 9 calls PII must be marked PII in the
      schema's data-classification section (and vice versa). "No PII captured" in the
      schema while the TRD lists PII is a FAIL.
- [ ] Referential actions in the schema do not make a promised operation impossible
      (e.g. an admin "remove product" story vs a `restrict` FK that blocks deletion).

## 6. No invented content

- [ ] Every number in a metric, NFR, or success criterion traces to the PRD/TRD, or is
      `TBD` with the question to ask. Any hard figure with no upstream source (e.g. an
      "80% checkout completion" target when the PRD marks it TBD) is a FAIL.
- [ ] Every problem statement, persona, and baseline claim cites evidence (a source,
      date, and sample) or carries a dated `TBD` validation plan. An unevidenced
      persona presented as fact is a FAIL; an unevidenced claim labelled as a
      hypothesis is acceptable.
- [ ] No invented personas, testimonials, logos, customers, or API endpoints.
- [ ] Assumptions are labelled as assumptions, with the "default if wrong" where the
      template asks for it, and a validation owner and date where the risk is high.

## 7. Open questions

- [ ] Every `Q#` referenced anywhere exists in that document's Open Questions table
      (a `Q7` cited but only `Q8`/`Q9` defined is a dangling reference - FAIL).
- [ ] Mirrored questions across docs use the same number and meaning (PRD Q1 = TRD Q1).
- [ ] Each open question that gates work has an owner and a "needed by".
- [ ] **No BLOCKING question is left as `TBD`.** A question whose answer changes the
      document's structure (DB engine, auth model, real vs placeholder payment, money
      format, whether shoppers have accounts, core entities, REST/GraphQL) must have
      been answered before the doc was written. If a structural decision is still
      `TBD`/`pending`, that is a FAIL: the author guessed structure or stalled. A `TBD`
      on a non-structural (OPTIONAL) detail is fine. The script fails on a line that
      carries both `BLOCKING` and `TBD`/`UNRESOLVED`/`OPEN` in `PRD.md`, `TRD.md`,
      `APP_FLOW.md`, `DESIGN_BRIEF.md`, `BACKEND_SCHEMA.md`, `IMPLEMENTATION_PLAN.md`,
      `DESIGN.md`, `schema/`, `implementations/`, and `design/patterns/`; lines marked
      RESOLVED, ANSWERED, CLOSED, or "no BLOCKING" are exempt.

## 8. Lifecycle closure

- [ ] PRD Definition of Done, TRD Definition of Done, and the IMPLEMENTATION_PLAN gates
      together cover every Must story and every NFR.
- [ ] The TRD test strategy covers every NFR with a named level, environment, gate, and
      owner; a performance, security, accessibility, or migration target with no test
      is a FAIL.
- [ ] Every PRD guardrail has an owner and a monitoring check, and no guardrail is
      absent from the TRD observability or test strategy.
- [ ] Every accepted ADR is linked from the TRD, and no accepted ADR contradicts the
      current design. A proposed or rejected ADR is not presented as current.
- [ ] The IMPLEMENTATION_PLAN dependency graph matches the feature `depends-on`
      frontmatter (no feature depends on something the graph omits, and vice versa).
- [ ] The critical path in the plan is a real path through the declared dependencies.
- [ ] Every phase exit-gate requirement has a home in the PRD (milestone, its
      Definition of Done, or an NFR), and no gate item is something the PRD schedules
      for a later phase. Identical wording is not required; a gate item the PRD places
      in another phase is a contradiction.

## 9. Offering to close open questions (optional, never blocking)

Follow Workflow step 7 in `SKILL.md`, which owns this procedure. These checks are
reported under R5 in `references/review-rubric.md`. The gate checks are:

- [ ] The offer happened once, with a recommended answer and 1-2 alternatives per
      question; unanswered questions stay `TBD`.
- [ ] Every answered question was written into the owning document and marked resolved.
- [ ] An answer that changed a fact triggered a re-run of the affected checks (Sec. 3-6).
- [ ] No structural question is still open; a blueprint with OPTIONAL questions open
      is still DONE.

---

## 10. UI design contract and implementation handoff

Apply this section only when rendered UI is in scope. Use
`references/ui-verification.md` for the full gate and evidence format.

- [ ] Routing is proportional: no design filler for backend-only work; small
      changes reuse an approved pattern; new UI features have a feature UI contract.
- [ ] Root `docs/DESIGN.md` owns executable visual rules and links authoritative
      token/component sources. `DESIGN_BRIEF.md` owns direction and approval when it
      is requested; otherwise `DESIGN.md` Sec. 0-1 owns them.
- [ ] Every feature with `ui: true` links `design/patterns/NN-<feature>.md`.
- [ ] Each UI contract defines user decision, content priority, layout, component
      reuse, states, content, accessibility, acceptance criteria, and required evidence.
- [ ] Required viewports and states are concrete and enumerable. App Flow owns
      behavior (or the PRD `Flow and states` section when App Flow is not requested);
      the UI contract owns visual treatment and does not duplicate flow facts.
- [ ] References are annotated with what to take and what not to copy.
- [ ] Project-specific anti-patterns have a product rationale and exception owner.
- [ ] Current `modern-web-guidance` guides were retrieved for applicable web
      capabilities, with guide IDs, fallbacks, and exceptions recorded; otherwise the
      limitation and alternative project standard are explicit.
- [ ] No BLOCKING design question remains open before design-ready handoff.
- [ ] Implementation UI done is evaluated separately using render evidence,
      hard gates, independent review, and at most two repair iterations before escalation.

A mechanical PASS is not visual approval. Automated accessibility checks and
screenshots do not replace manual keyboard, assistive-technology, or usability
review when applicable.

---

## 11. Evidence, glossary, and decision records

Apply this section when `DISCOVERY.md`, `GLOSSARY.md`, or `decisions/` is in scope.
Each artifact has one owner and one job; none may restate another document's facts.

- [ ] Every finding in `DISCOVERY.md` separates observation from inference, names
      its method and sample, and carries a confidence level. No real name, contact
      detail, or identifying quote is stored.
- [ ] Every problem, persona, and baseline claim in the PRD cites a finding or a
      direct source; a `TBD` names the validation method, owner, and date.
- [ ] Every shared term appears once in `GLOSSARY.md` with the canonical spelling,
      a one-sentence definition, and a source link to the document that owns the
      fact. A forbidden alias is not used in any other document.
- [ ] Every ADR records one decision, its context, its consequences (including
      negative ones), and the rejected alternatives. Accepted ADRs are immutable;
      a changed decision is a new ADR with `superseded-by` set on the old one.
- [ ] The TRD links every accepted ADR that shaped it, and the ADR does not restate
      the current schema, API, or plan.
- [ ] A `proposed` ADR is not presented as agreed. If the decision is still open,
      it is a BLOCKING question in the owning document, not an accepted ADR.

---

## Reporting

End the run with the rubric table, the mechanical table, and one next action.

```
| Dim | Score | Evidence or defect                                |
|-----|-------|---------------------------------------------------|
| R1  | 2     | US1-US3 -> FR1-FR4 -> T01-T03, each defined once  |
| R2  | 0     | PLAN Sec. 3 puts totals in P1; PRD Sec. 10 defers |
| ... | ...   | ...                                               |
VERDICT: FAIL
```

The mechanical detail sits beside it, one line per failing check:

```
| Check                  | Result | Evidence                                        |
|------------------------|--------|-------------------------------------------------|
| Link resolution        | PASS   | 84 links resolved                               |
| ID traceability        | FAIL   | 04-admin-products.md:20 cites US9 (PRD US1-US8) |
```

A FAIL that the user accepts becomes `WAIVED` with the reason recorded next to it.
Otherwise the blueprint is not done. `UNVERIFIED` is reported as-is: it means the
semantic gate did not run or left a dimension unproven.
