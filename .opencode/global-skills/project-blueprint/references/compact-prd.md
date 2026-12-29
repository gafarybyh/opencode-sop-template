# Compact PRD

Write one useful document, normally `docs/PRD.md`. Reuse the existing product
brief if it already owns these facts. Write prose in the user's language; keep
IDs, code, and file names ASCII. Remove prompts and omit empty optional sections.

When `APP_FLOW.md` is not requested, add a `Flow and states` section here: the
screens in order and the state names each screen can show. That section then owns
state names for the UI contract.

---

# <Project or feature> - Product requirements

Status: draft / approved (only after user approval)

## Goal and users

- Who uses this, what problem they have, and what the first release should do.
- Success: <primary metric and target>; guardrail: <metric that must not regress,
  or none (new)>.
- Evidence: <source, date, sample> or `TBD` with the validation method, owner, and
  date. An unevidenced problem is a hypothesis; label it so.

## Scope and acceptance

Reuse existing IDs. For stable `REQ-*` IDs, use the same bold bullet format
as the `US1` example (e.g. `- **REQ-AUTH-001** (Must) ...`).

- **US1** (Must) <what the user needs to do>.
  - Acceptance: Given <context>, when <action>, then <observable result>.
- Out of scope: <what this release will not do>.

## Constraints

- For web UI: supported devices and any agreed limits. If unclear, keep
  responsive QA; do not infer desktop-only from the primary audience.
- Include at least one measurable constraint (performance, security, privacy, or
  accessibility) or an explicit `N/A` with the reason. A compact PRD still needs
  one promise a test can check.
- Other constraints only if relevant (for example offline use or privacy).

## Flow and states

Omit this section when `APP_FLOW.md` exists.

- Happy path: <screen> -> <screen> -> <outcome>.
- Screens and the states each can show: `<screen>: ready, loading, empty, error`.

## Open questions

| ID | Question | Owner | Needed by |
|---|---|---|---|
| Q1 | <optional decision still open> | <owner if known> | <milestone if known> |

No table is needed if there are no open questions. Record agreed decisions as
facts; mark undecided details as `TBD`. Do not require a stack, schema, metrics,
or a separate plan to finish this document. Add links only to relevant files
that exist after the run. Canonical terms live in `GLOSSARY.md` when one exists.
