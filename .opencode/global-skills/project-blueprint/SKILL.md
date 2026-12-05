---
name: project-blueprint
description: "Write pre-development docs for a project or feature under docs/. Default to one compact PRD, write only selected docs when requested, or create a full linked blueprint for complex work. Use for a PRD, project spec, or 'buat blueprint project'. Does not write application code."
argument-hint: "<project or feature> | <compact / selected docs / full / continue>"
version: 1.1.0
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

Reuse the project's existing docs, names, and formats. Add depth later without
rewriting agreed facts. Before writing, state the mode and target paths. Ask
only for missing decisions that affect those targets. Never create an unrequested
prerequisite silently; link an existing equivalent or ask if the missing decision
or doc is needed for this run.

## Full output layout (only applicable files, under `docs/`)

```
docs/
|-- PRD.md
|-- TRD.md
|-- APP_FLOW.md
|-- DESIGN_BRIEF.md
|-- BACKEND_SCHEMA.md
|-- IMPLEMENTATION_PLAN.md          # thin master index
`-- implementations/
    |-- NN-<feature>.md             # one spec per feature
    `-- tasks/
        `-- <feature>/
            `-- TNN-<task>.md       # one task per file
```

## The six documents and their order

Documents depend on each other; generate upstream first, then link down.

```
PRD (what & why)
 `--- TRD (how, technically)
     |--- APP_FLOW (user journey)
     |--- DESIGN_BRIEF (visual direction)
     `--- BACKEND_SCHEMA (data model)
         `--- IMPLEMENTATION_PLAN (execution: master + features + tasks)
```

| # | Document | Answers | Template |
|---|---|---|---|
| 1 | PRD | What and why | `references/prd.md` |
| 2 | TRD | How, technically | `references/trd.md` |
| 3 | App Flow | The user's journey | `references/app-flow.md` |
| 4 | Design Brief | Visual direction | `references/design-brief.md` |
| 5 | Backend Schema | The data model | `references/backend-schema.md` |
| 6 | Implementation Plan | Order of execution | `references/implementation-plan.md`, `references/feature.md`, `references/task.md` |

Load only the template(s) for the document(s) you are writing now. Do not load all
six at once.

## Question tiers (BLOCKING vs OPTIONAL)

Not every unknown is equal. Separate them so the run never silently guesses a
structure-defining decision, and never stalls on trivia.

- **BLOCKING** - an answer that changes the *structure* of a document. Ask before
  writing that document and **wait**; do not pick a default for a BLOCKING question.
  Examples: data store / DB engine, auth model, payment gateway (real vs placeholder),
  money format, whether shoppers have accounts, core entities, whether the API is
  REST/GraphQL. Writing past a BLOCKING question means you are inventing structure.
- **OPTIONAL** - everything else. Do not stop for it. Use a confirmed default,
  label a proposed default as an assumption, or record `TBD` with the question.
  OPTIONAL questions never block a document.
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
  answer" cover free input. Batch related questions in one call (up to 5). If no such
  tool exists, fall back to a numbered text list with the same order: recommended
  first, alternatives after.

## Workflow

1. **Ground first.** List `docs/`. If a document already exists, read it and
   extend it - never overwrite silently. Ask before replacing anything.
2. **Scope the run.** Use the requested mode or default to Compact. Ask only
   unanswered questions that matter to the requested docs, up to 5 at once.
   Mark each **BLOCKING** or **OPTIONAL** and attach a recommendation and 1-2
   alternatives. Wait for blocking answers before writing the affected document.
   Do not ask about DB, auth, or API choices for a PRD that does not depend on them.
3. **Write the selected docs upstream -> downstream.** Keep unapproved choices
   as proposals, not facts. For web, record supported devices in the PRD. Keep
   responsive QA when unclear. Do not create or change `docs/qa-viewports.json`
   in a blueprint run; flag policy conflicts for separate confirmation. A TRD
   can propose a stack; `/stack` detects what the project actually uses.
4. **Split the plan when requested.** The master is an index; features and tasks
   each get their own files. Do not add a plan to a compact PRD.
5. **Cross-link, do not duplicate.** Use relative links to actual relevant files
   that exist at verification time. Treat links in reference templates as examples;
   omit them when targets are out of scope. Do not invent IDs for missing docs.
   Reuse requirement IDs or stable links from their owning doc in features,
   tasks, and acceptance evidence. Verify inherited names and formats manually
   when the script cannot resolve them (see `references/verification.md` Sec. 3).
6. **Verify before you report.** Use `references/verification.md` and pass each
   requested output (including child specs/tasks) as `--file <path-relative-to-docs>`
   to `scripts/verify_blueprint.py docs`. Review applicable content checks and
   report `Check | PASS/FAIL/WAIVED/N/A | Evidence`. Give a reason for each N/A. Fix
   failures, or record each as an explicit, user-accepted exception. Do not report
   "done" while any check FAILs silently. Prefer an independent checker (the
   `reviewer` subagent) so the author is not the only reviewer.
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
  decisions; the schema owns the data model. Never restate a fact in a second
  file - link to it.
- **Diagrams are derived views.** Draw flow (App Flow Sec.  Diagram), ERD (Backend
  Schema Sec.  ERD), architecture (TRD Sec.  System architecture), and feature dependencies
  (Implementation Plan Sec.  Dependencies) with **Mermaid**, using stable types only
  (`flowchart`, `sequenceDiagram`, `erDiagram`, `stateDiagram-v2`, `journey`; avoid
  the experimental C4 / `architecture-beta`). A diagram never becomes a second source
  of truth: the tables and text own the facts and the diagram only mirrors them -
  when they differ the table wins and a mismatch is a review question. Update the
  diagram in the same change, keep each small, and split by area rather than one
  mega-diagram.
- **Anti-god-file.** `IMPLEMENTATION_PLAN.md` is an index, target <= 1 page: it
  holds objectives, scope, phases, milestones, a feature table, dependencies &
  critical path, risks, gates, cadence, and go-live - never the task list. Feature
  files target <= 200 lines; task files <= 100 lines. Past that, split.
- **Measurable over adjectives.** Metrics and NFRs carry numbers ("LCP < 2.5 s",
  "+15% conversion"), never "fast" or "better UX".
- **Existing project: inherit.** If `docs/` already has documents or a codebase
  exists, match their shape and naming; do not impose this template's names over an
  established convention. Report differences.
- **No invented content.** No fake metrics, personas, testimonials, or APIs. Mark
  unknowns as `TBD` with the question to ask - except BLOCKING unknowns, which must
  be answered before the affected document is written, never left as `TBD` (see
  Question tiers).
- **ASCII only, no mojibake.** Write every file in plain ASCII: no smart quotes,
  em/en dashes, arrows, box-drawing, or other non-ASCII symbols. Write `->`, `-`,
  `>=`, `<=`, `x`, `...`, `section` (or `Sec.`) instead. Non-ASCII shows up as
  garbled characters (mojibake) in Windows consoles and editors on cp1252/cp936,
  so keep the text ASCII and save files as UTF-8 without a BOM.

## Done

Every requested document exists under `docs/`, with valid links and no unresolved
BLOCKING questions for the agreed scope. Split the implementation plan only when
it is in scope. All applicable checks pass or have an explicitly user-accepted
waiver; N/A always needs a reason. Report paths, evidence, and the next action.
Document verification is not product approval or proof that an app works. Ask
for scope approval if missing; do not start development as part of this run.
