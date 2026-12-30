---
name: project-blueprint
description: "Write pre-development docs for a project or feature under docs/. Default to one compact PRD, add a TRD/schema/plan tier only when the scope needs it, record hard-to-reverse decisions as ADRs, and add UI design contracts when UI is rendered. Use for a PRD, project spec, or 'buat blueprint project'. Use also when an agent needs a spec to implement from. Not for code review, implementation, or editing product docs outside a blueprint run."
argument-hint: "<project or feature> | <compact / selected docs / full / continue>"
version: 1.8.0
metadata:
  opencode/slash: "true"
---

# Project Blueprint

Turn a rough idea into planning documents under `docs/`. This skill writes
planning documents only, never application code.

## Choose the smallest useful scope

| Mode | Use when | Output |
|---|---|---|
| Compact (default) | A small project, a rough idea, or no requested document set | One `docs/PRD.md` using `references/compact-prd.md` (or update the existing equivalent) |
| Selected | The user names one or more documents or wants a feature spec | Only the requested docs. Use the compact template for PRD-only unless detailed PRD is requested. |
| Full | The user requests a full blueprint or accepts one for complex work | The applicable documents in the layout below. Mark omitted areas `N/A` with a reason; do not create filler files. |
| Continue | An earlier run left a blueprint partly written or stale | Only the missing or stale documents, resumed in upstream order |

**Continue** re-grounds first: report which applicable documents exist, which are
missing, and which are stale (an open BLOCKING question, or a `Last updated` older
than the last agreed change), then write or update the first incomplete document in
upstream order and stop there for confirmation. Never regenerate an existing
document in this mode.

Reuse the project's existing docs, names, and formats. Add depth later without
rewriting agreed facts. Before writing, state the mode and target paths. Ask
only for missing decisions that affect those targets. Never create an unrequested
prerequisite silently; link an existing equivalent or ask if the missing decision
or doc is needed for this run.

## Full output layout (only applicable files, under `docs/`)

```
docs/
|-- DISCOVERY.md                   # optional evidence for problem/users/baseline
|-- PRD.md
|-- GLOSSARY.md                    # optional canonical terms
|-- TRD.md
|-- APP_FLOW.md                    # optional
|-- DESIGN_BRIEF.md                # optional
|-- DESIGN.md                      # executable UI contract; UI scope only
|-- BACKEND_SCHEMA.md
|-- IMPLEMENTATION_PLAN.md         # thin master index
|-- decisions/
|   `-- ADR-NNN-<slug>.md          # optional; one hard-to-reverse decision each
|-- design/
|   |-- patterns/
|   |   `-- NN-<feature>.md         # feature UI contract; UI scope only
|   `-- references/                 # approved annotated references; optional
`-- implementations/
    |-- NN-<feature>.md             # one spec per feature
    `-- tasks/
        `-- <feature>/
            `-- TNN-<task>.md       # one task per file
```

## Document tiers (what a run actually needs)

Take the lowest tier that covers the scope; a higher tier adds documents, never
replaces a lower one. Do not write documents the tier does not ask for.

| Tier | Documents | Use when |
|---|---|---|
| 1 - Spec | `PRD.md` | Default. Any small project or rough idea. |
| 2 - Build | `TRD.md`, `BACKEND_SCHEMA.md` (when data exists), `IMPLEMENTATION_PLAN.md` plus feature/task files | Backend, data model, or more than eight tasks |
| 3 - UI | `DESIGN.md`, `design/patterns/NN-<feature>.md` | Rendered UI |
| Optional | `DISCOVERY.md`, `GLOSSARY.md`, `decisions/ADR-NNN-*.md`, `APP_FLOW.md`, `DESIGN_BRIEF.md` | The user asks for them, or the evidence, shared terms, decisions, flow, or design intent need their own owner |

Optional document triggers:

- `DISCOVERY.md` - the problem, persona, or baseline needs evidence that will be
  cited more than once, or the user asks how the problem was validated.
- `GLOSSARY.md` - two or more documents share a domain term, or a synonym is likely.
  A one-document project with no ambiguous terms omits it.
- `decisions/ADR-NNN-*.md` - a choice is expensive to reverse, crosses teams, or
  sets a constraint others must follow. A reversible local choice needs no ADR.
- `APP_FLOW.md` - the journey outgrows a PRD section or another agent consumes it.
- `DESIGN_BRIEF.md` - visual direction needs its own approval and references.

When an optional document is absent, its facts need one owner:

- No `APP_FLOW.md`: the PRD carries a `Flow and states` section, and that section
  owns screen and state names. A UI contract only references them.
- No `DESIGN_BRIEF.md`: root `DESIGN.md` owns the direction. Sec. 0 Header names
  the approver and Sec. 1 records the visual direction and success signal.
- No `DISCOVERY.md`: the PRD problem and persona sections carry the evidence line
  inline, or a dated `TBD` with the validation plan. Never leave the evidence with
  no owner.
- No `GLOSSARY.md`: the PRD owns the canonical term in its prose, and every other
  document copies that spelling. The first time a second spelling appears, create
  the glossary or treat it as a review defect.
- No ADR: the TRD Sec. 6 records the chosen option, the rejected alternatives, and
  why. The moment the decision becomes expensive to reverse, split it into an ADR.

## Document order

Documents depend on each other; generate upstream first, then link down.

```
DISCOVERY (evidence)                  # optional
 `--- PRD (what & why)
      |--- GLOSSARY (canonical terms)  # optional, links every owner
      `--- TRD (how, technically)
          |--- ADR (one decision each)  # optional, immutable
          |--- APP_FLOW (user journey)
          |--- DESIGN_BRIEF (visual direction)
          `--- BACKEND_SCHEMA (data model)
              `--- IMPLEMENTATION_PLAN (execution: master + features + tasks)
```

| # | Document | Answers | Template |
|---|---|---|---|
| 0 | Discovery (optional) | What evidence supports the problem and users? | `references/discovery.md` |
| 1 | PRD | What and why | `references/prd.md` |
| 1b | Glossary (optional) | What is the one word for this term? | `references/glossary.md` |
| 2 | TRD | How, technically | `references/trd.md` |
| 2b | ADR (optional) | Why this hard-to-reverse choice? | `references/adr.md` |
| 3 | App Flow (optional) | The user's journey | `references/app-flow.md` |
| 4 | Design Brief (optional) | Visual direction | `references/design-brief.md` |
| 5 | Backend Schema | The data model | `references/backend-schema.md` |
| 6 | Implementation Plan | Order of execution | `references/implementation-plan.md`, `references/feature.md`, `references/task.md` |

Load only the template(s) for the document(s) in the current tier. Never load every
template at once. The glossary and ADR templates are loaded only when those
artifacts are in scope.

## UI scope routing

UI scope adds downstream artifacts; it does not replace a lower tier.
New UI features and feature specs with `ui: true` generate or update a full root
`docs/DESIGN.md` and a feature UI contract before implementation tasks. Task-only
small changes reuse the authoritative source/existing pattern, record their delta
and evidence in the task, and update root `DESIGN.md` only when it already exists;
do not create a minimal root document or a new pattern by default. `DESIGN.md`
stays at the docs root whenever used.

| UI scope | Required artifacts |
|---|---|
| No rendered UI | Mark design checks `N/A` with a reason; create no design filler. |
| Task-only small change inside an approved pattern | Reuse the authoritative source/existing pattern and record delta plus UI verification in the task. Update root `DESIGN.md` only if it already exists; do not create a minimal root or new pattern. A feature spec with `ui: true` uses the full new-UI row instead. |
| New page or UI feature | Root `DESIGN.md` plus `design/patterns/NN-<feature>.md` using `references/ui-contract.md`. |
| New design system or rebrand | Approved direction (`DESIGN_BRIEF.md`, or `DESIGN.md` Sec. 0-1 when the brief is omitted), root `DESIGN.md`, annotated references, feature contracts, and human approval before implementation. |

Use `references/design-system.md` for root `DESIGN.md` and
`references/ui-verification.md` for design-ready and implementation gates. Reuse
an existing authoritative design system instead of creating a parallel one.

**Art direction before layout.** New UI settles the visual identity before page
rules: register (restrained or directed), visual concept, composition, type
voice, colour, shape and surface, iconography, and one distinctive element, each
with a rationale in `DESIGN.md` Sec. 1 (or `DESIGN_BRIEF.md` Sec. 8 when that
document is requested). A style adjective with no decision behind it is not a
direction. The archetype still sets what the surface optimises for; one product
does not borrow another product's look. Reference research is optional and
proportional: skip it when an approved system already settles the direction, and
state that you did.

## Question tiers (BLOCKING vs OPTIONAL)

Not every unknown is equal. Separate them so the run never silently guesses a
structure-defining decision, and never stalls on trivia.

- **BLOCKING** - an answer that changes the *structure* of a document. Ask before
  writing that document and **wait**; do not pick a default for a BLOCKING question.
  Examples: data store / DB engine, auth model, payment gateway (real vs placeholder),
  money format, whether shoppers have accounts, core entities, whether the API is
  REST/GraphQL, and the canonical name of a core entity when it would rename a
  table, column, or endpoint. Writing past a BLOCKING question means you are
  inventing structure.
  For UI scope, BLOCKING examples include the authoritative design-system location,
  target platform/browser policy, accessibility standard, required component library,
  and visual direction/approver for a new identity. Do not ask these for a PRD with
  no UI dependency.
- **OPTIONAL** - everything else. Do not stop for it. Use a confirmed default,
  label a proposed default as an assumption, or record `TBD` with the question.
  OPTIONAL questions never block a document. A term spelling that does not change
  a stored field or endpoint is OPTIONAL: pick the clearer word, record it in
  `GLOSSARY.md`, and let review challenge it. A missing piece of evidence is also
  OPTIONAL: write a dated `TBD` with the validation plan instead of stalling.
- **When unsure, default to OPTIONAL.** Only escalate to BLOCKING when two plausible
  answers would produce materially different documents that are expensive to unwind.
- **State the classification when you ask**, e.g. "BLOCKING: which DB?" vs
  "OPTIONAL: X is proposed, not approved." A BLOCKING question that the user
  cannot answer yet is a decision to stop and say so, not to guess.
- **Always offer a recommendation.** For every question - BLOCKING and OPTIONAL - lead
  with the option you recommend plus one line of why (grounded in the docs, the stated
  constraints, or a clearly labelled default - never invented), then 1-2 alternatives,
  so the user can accept in one word. Example: "BLOCKING - DB engine? Recommend
  PostgreSQL 16 (relational integrity for orders/totals; matches a small catalog).
  Alternatives: MySQL 8, SQLite (dev only)." A recommendation on a BLOCKING question
  is still only a suggestion: wait for the user's confirmation; never treat your own
  recommendation as the answer.
- **Ask through the interactive question tool.** When the harness provides one (e.g.
  opencode's question tool), present questions as a picker the user selects from -
  not a wall of prose. Put the recommended option **first** and mark it
  `(Recommended)`, follow with 1-2 alternatives, and let the tool's own "type your own
  answer" cover free input. Batch related questions in one call (up to 4, the common
  picker limit). If no such tool exists, fall back to a numbered text list with the
  same order: recommended first, alternatives after.

## Harness notes

Steps above name capabilities, not a product. Map each to what the harness provides
and keep the behaviour; state the substitution once in the report.

- Interactive question tool -> any picker that returns a choice; without one, a
  numbered list with the recommended option first.
- `reviewer` subagent -> any independent reviewer that did not write the docs (a
  subagent, or a second model). Reading your own work back is not verification:
  without an independent reviewer, report the semantic gate as `UNVERIFIED`, never
  as PASS.
- `rtk python` -> plain `python`, or `py -3` on Windows, when `rtk` is absent.
- `/stack` and `modern-web-guidance` are optional; when absent, inspect the
  repository directly and record the limitation in the affected document.

## Workflow

1. **Ground first.** List `docs/`, `docs/decisions/`, and any `DISCOVERY.md` or
   `GLOSSARY.md`. If a document already exists, read it and extend it - never
   overwrite silently. Ask before replacing anything.
2. **Scope the run.** Use the requested mode or default to Compact. Determine
   whether rendered UI, discovery evidence, shared terms, or a hard-to-reverse
   decision is in scope, and select the smallest routing row that fits. Ask only
   unanswered questions that matter to the requested docs, up to 4 at once. Mark
   each **BLOCKING** or **OPTIONAL** and attach a recommendation and 1-2
   alternatives. Wait for blocking answers before writing the affected document.
   Do not ask about DB, auth, API, or design choices for documents that do not
   depend on them.
3. **Write the selected docs upstream -> downstream.** Keep unapproved choices
   as proposals, not facts. Cite evidence for every problem, persona, and baseline
   claim; a `TBD` carries a validation method, owner, and date. When a
   hard-to-reverse choice is made, write an ADR under `decisions/` and link it from
   TRD Sec. 6 and Sec. 12 instead of burying it in prose. Every FR names a
   `Verify by` method, and TRD Sec. 10 states the test strategy that executes it.
   Every PRD metric target names a guardrail. Canonical terms live in
   `GLOSSARY.md` when it exists, and every document uses that spelling. For web,
   record supported devices in the PRD. When UI
   is in scope, new UI features and `ui: true` specs create or update full root
   `docs/DESIGN.md` and applicable feature UI contracts before implementation
   tasks. Task-only small changes reuse approved patterns, record their delta in
   the task, and update root only when it already exists. For web UI, read
   `modern-web-guidance` when available and search/retrieve current guides for
   each applicable capability; record guide IDs, fallbacks, and exceptions in
   `DESIGN.md` when applicable, otherwise in the task UI evidence/existing pattern.
   Record the art direction in `DESIGN.md` Sec. 1 before the visual rules, and the
   asset plan when assets are in scope. Do not collect design references when the
   project already has an approved design system; record that decision.
   Repeat the focused
   search at implementation start. Keep responsive QA when unclear. Do not create
   or change `docs/qa-viewports.json` in a blueprint run; flag policy conflicts
   for separate confirmation. A TRD can propose a stack; `/stack` detects what
   the project actually uses.
4. **Split the plan when requested.** The master is an index; features and tasks
   each get their own files. Do not add a plan to a compact PRD.
5. **Cross-link, do not duplicate.** Use relative links to actual relevant files
   that exist at verification time. Link the glossary from every document that
   uses a shared term, and link each ADR from the TRD decision that it records.
   Treat links in reference templates as examples;
   omit them when targets are out of scope. Do not invent IDs for missing docs.
   Reuse requirement IDs or stable links from their owning doc in features,
   tasks, and acceptance evidence. Verify inherited names and formats manually
   when the script cannot resolve them (see `references/verification.md` Sec. 3).
6. **Verify before you report.** Use `references/verification.md` and pass each
   requested output (including child specs/tasks) as `--file <path-relative-to-docs>`
   to `scripts/verify_blueprint.py docs`. Review applicable content checks and
   report `Check | PASS/FAIL/WAIVED/N/A | Evidence`. Give a reason for each N/A. Fix
   failures, or record each as an explicit, user-accepted exception. Do not report
   "done" while any check FAILs silently. Apply `references/review-rubric.md`
   through an independent reviewer; without one, report the semantic gate as
   `UNVERIFIED`.
7. **Offer to close open questions (optional, never blocking).** After the docs
   verify, collect every `TBD` / Open Question relevant to this run into one table
   (`Q# | Doc | Question | Owner | Needed by`) and ask the user once which, if any,
   they want to answer now. When you present them, give each question a recommended
   answer (with a one-line why) plus 1-2 alternatives, so the user can accept with one
   word - through the interactive question tool when available (recommended option
   first). By this point every BLOCKING question must already be answered - if a structural decision is still `TBD`, stop and resolve it first
   (verification Sec. 7 will FAIL otherwise); the offer here is only for OPTIONAL
   questions. For each answer, update the owning document and mark the question
   resolved - never invent an answer for one the user leaves open. Anything
   unanswered stays `TBD`. If an answer changes a fact, re-run the affected
   verification checks (Sec. 3-6). This is an offer, not an interrogation: a
   blueprint is still "done" with OPTIONAL open questions left open.
8. **Report.** List the files created, the verification table, the open questions
   still open, and the one next action.

## Rules

- **One source of truth per fact.** The PRD owns what/why; the TRD owns technical
  decisions; the schema owns the data model; the glossary owns the canonical word;
  an ADR owns one decision and is never rewritten. Never restate a fact in a
  second file - link to it. `DESIGN_BRIEF.md` owns design intent; root `DESIGN.md`
  owns executable visual rules; actual token/component sources own their
  values/APIs; App Flow owns behavior/state definitions (or the PRD `Flow and
  states` section when App Flow is absent); UI contract frontmatter owns the
  render matrix and only references those state definitions; feature UI contracts
  own feature-specific visual application.
- **Terms have one owner.** One spelling per term, recorded in `GLOSSARY.md` when
  it exists. A synonym is a defect in the document that used it, not a style choice.
- **Decisions are records.** A hard-to-reverse choice gets an ADR with context,
  decision, consequences, and rejected alternatives. Accepted ADRs are immutable;
  a changed decision is a new ADR that supersedes the old one.
- **Evidence before assertion.** A problem, persona, or baseline cites a source,
  date, and sample, or carries a dated `TBD` with the validation plan. An
  unevidenced claim is a hypothesis and must be labelled as one.
- **Every requirement is verifiable.** Each FR names `test`, `inspection`,
  `analysis`, or `demonstration` in `Verify by`, and TRD Sec. 10 explains how that
  method runs. A requirement with no verification method is a wish.
- **Guardrails protect metrics.** Every success target names what must not
  regress, and every guardrail has an owner and a monitoring check.
- **Reuse before invent.** Inspect approved tokens, components, and patterns before
  creating UI. New tokens, dependencies, component forks, and visual exceptions
  need a documented gap and the named approver; agents cannot approve themselves.
- **Make design reviewable.** Translate adjectives into observable rules, declare
  viewports/states/acceptance criteria, and require render evidence. Anti-slop
  rules must be project-specific and explain their rationale, not universal bans.
- **Identity before decoration.** A product UI carries a chosen visual concept
  and one distinctive element, not a default component look. Never add an image,
  icon, or effect to fill space; every asset carries product information and
  records its source and license when third-party. A reference is a source of a
  technique, never a layout to clone.
- **Render before UI done.** Blueprinting defines required evidence; implementation
  supplies screenshots, commands, manual checks, and independent review. Use at
  most two repair iterations before escalating unresolved Blocker/Major issues.
- **Diagrams are derived views.** Draw flow (App Flow Sec.  Diagram), ERD (Backend
  Schema Sec.  ERD), architecture (TRD Sec.  System architecture), and feature dependencies
  (Implementation Plan Sec.  Dependencies) with **Mermaid**, using stable types only
  (`flowchart`, `sequenceDiagram`, `erDiagram`, `stateDiagram-v2`, `journey`; avoid
  the experimental C4 / `architecture-beta`). A diagram never becomes a second source
  of truth: the tables and text own the facts and the diagram only mirrors them -
  when they differ the table wins and a mismatch is a review question. Update the
  diagram in the same change, keep each small, and split by area rather than one
  mega-diagram.
- **Anti-god-file.** `IMPLEMENTATION_PLAN.md` is an index, never the task list:
  objectives, scope, phases, milestones, a feature table, dependencies and critical
  path, risks, gates, cadence, go-live. Size limits live in
  `references/verification.md` Sec. 1; past them, split.
- **Measurable over adjectives.** Metrics and NFRs carry numbers ("LCP < 2.5 s",
  "+15% conversion"), never "fast" or "better UX".
- **Existing project: inherit.** If `docs/` already has documents or a codebase
  exists, match their shape and naming; do not impose this template's names over an
  established convention. Report differences.
- **No invented content.** No fake metrics, personas, testimonials, or APIs. Mark
  unknowns as `TBD` with the question to ask - except BLOCKING unknowns, which must
  be answered before the affected document is written, never left as `TBD` (see
  Question tiers).
- **Language and encoding.** Write prose in the user's language. Keep ASCII for
  code, IDs, frontmatter values, file names, and diagram labels, and avoid
  typographic punctuation everywhere (smart quotes, em/en dashes, arrows,
  box-drawing): it renders as mojibake in Windows consoles on cp1252/cp936. Write
  `->`, `-`, `>=`, `<=`, `x`, `...`, `Sec.` instead. Save UTF-8 without a BOM.
  Non-ASCII letters in prose are allowed and must stay valid UTF-8; the verifier
  rejects only BOM, invalid encoding, and typographic punctuation.

## Maintenance

When changing this skill, update `version` and `CHANGELOG.md`, then run
`python scripts/test_verify_blueprint.py`, `python scripts/run_evals.py golden`, and
`python scripts/run_evals.py mechanical`. After changing a template, also stage one
corpus case and score an independent review of it: `stage --case <id> --out <dir>`
then `score --case <id> --report <review.json>`.

## Done

Every requested document exists under `docs/`, with valid links and no unresolved
BLOCKING questions for the agreed scope. Split the implementation plan only when
it is in scope. All applicable checks pass or have an explicitly user-accepted
waiver; N/A always needs a reason. Report paths, evidence, and the next action.
When in scope, the evidence, glossary, and decision records are complete:

- Every problem, persona, and baseline claim cites evidence or a dated `TBD`
  validation plan.
- Every shared term appears once in `GLOSSARY.md`; no document uses a synonym.
- Every hard-to-reverse decision has an accepted ADR, linked from the TRD.
- Every FR names a `Verify by` method; the TRD test strategy covers every NFR and
  every PRD guardrail has a monitoring check.

For UI scope, design-ready additionally requires authoritative sources, concrete
viewports/state references, and no open BLOCKING design question. New UI features
and `ui: true` specs require full root `DESIGN.md` plus feature UI contracts.
Task-only small changes may reuse an existing approved pattern without creating
root `DESIGN.md`; they record the delta and evidence in the task and update root
only when it already exists. Document verification is not product approval,
visual approval, or proof that an app works. Implementation UI done is a separate
later gate under `references/ui-verification.md`. Ask for scope approval if
missing; do not start development as part of this run.
