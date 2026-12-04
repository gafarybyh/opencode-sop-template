# SOP — Development (phases 0-7)

Use the smallest workflow that proves the change. This file owns **when** to
verify; [QUALITY_GATE.md](QUALITY_GATE.md) owns **what** passes and the evidence.
Keep outputs short: command/check, exit code, and actionable failures; keep
full logs and screenshots as artifacts instead of copying them into chat.

## Phase 0a — Ground the task

Discover relevant `docs/` requirements and quote the constraint before editing;
if there are none, state the user's requirement. Read only what affects the
change. Report code-vs-doc conflicts. Use real project code or official docs to
verify unfamiliar APIs. Do not invent missing behavior or edit docs unasked.

## Phase 0b — Detect the stack

Use `.opencode/STACK.md` and the matching file under `stacks/`. If the stack
record is missing or outdated, follow [STACKS.md](STACKS.md). Confirm commands
against manifests or project scripts. Do not guess a framework or scaffold into
an unknown repo. For greenfield work, use the official CLI, organize by feature,
follow backend conventions, and keep tests with the existing test layout.

## Phase 1 — Understand the code

Read the nearest implementation and tests. For broad exploration, follow
[CONTEXT.md](CONTEXT.md) §3: query a usable graph before bulk grep. For a known
small scope, read files directly. Run `rtk node .opencode/scripts/preflight.mjs`
for `GRAPH:` and `VERIFY-MODE:`. Use `--build` only when a graph is needed:
check `.graphifyignore` against the real project first (exclude generated files,
dependencies, secrets and scratch; preserve relevant source/docs), then remove
its `TEMPLATE STARTER` marker. On graph failure, report it and use the CONTEXT
fallback; do not bypass the guard. Use `explore` for broad unfamiliar scope.

## Phases 2–3 — Plan in proportion to the change

- Known one-concern fix: plan inline; ask only about decisions that materially
  change behavior or scope. Use `planner` for new modules, unclear contracts,
  or non-obvious data flow; agree on material product/design decisions first.
- `rtk node .opencode/scripts/classify.mjs --files <comma-separated-paths>`
  gives a preliminary class for known paths. Classify the actual diff with
  `rtk node .opencode/scripts/classify.mjs` before final verification; note or
  isolate unrelated work. Raise the computed class if the impact warrants it;
  never lower it. Use [QUALITY_GATE.md](QUALITY_GATE.md) for final gate coverage.
- Small, isolated docs/config and logic fixes can use the Fast-path below.

## Phase 4 — Build

- Follow adjacent patterns; keep one concern per diff. Build data/types and
  logic before UI polish. Start UI work with the relevant skill and
  [DESIGN_LAW.md](DESIGN_LAW.md); render a focused preview early when useful as
  implementation feedback, not as final gate evidence.
- Write a failing regression test before a bug fix when a runner exists;
  cover new behavior with tests. Report a missing runner; do not add one unasked.
- Before changing auth/session/permissions, get `reviewer` guardrails and record
  them; repeat review before Done. This applies even when verification is fast.
  Validate at boundaries, encode output, and never leak credentials.
- Server/schema changes must create `qa-api.config.json` if missing. Follow
  [stacks/_backend.md](stacks/_backend.md) for API contract before callers, smoke
  coverage, migrations and rollback. Pin lockfile changes and run the dependency
  audit when dependencies change; fast mode does not postpone that audit.

### Verify checkpoint (beginning of verification, not after each edit)

Read `.opencode/verify-mode` via preflight. It is a local preference, separate
from `STACK.md`; missing or invalid values default to `fast`. Read once per task
and don't turn a one-off answer into a persisted preference without permission.

| Mode | Ordinary coding task |
|---|---|
| `fast` (default) | Scoped checks once per coherent change, no confirmation prompt. |
| `auto` | Run full verification for the final diff without prompting. |
| `ask` | Ask once: full now, no checks (`DEFERRED`), or scoped lint only (`LINT-ONLY`). |
| `off` | Skip ordinary verification only with the user's explicit written waiver and reason; otherwise defer. |

`/ship` or an explicit request for full verification selects **full** for that
run regardless of the stored mode, without changing the preference. It does
not imply permission to commit, push or open a PR. Class A needs only applicable
lightweight checks locally; never start a full build/browser run just for it.

## Phase 5a — Fast iteration (not a release gate)

1. Review the diff once. Check syntax/lint/format for changed files where the
   project has supported commands. Run an affected typecheck and the nearest
   impacted tests when the stack offers scoped commands. If a check cannot be
   scoped (e.g. project-wide `tsc`), defer it rather than inventing flags or
   silently running the full suite. Use no new dependency for verification.
2. Skip full build, whole-repo checks, `qa-api` coverage/smoke, `qa-gate` render,
   screenshots, device sweeps and the final handoff ceremony by default. Keep
   required early security review and use a focused runtime check when needed
   to resolve a material risk. If risk warrants full verification now, state
   why and run it or report the blocker; don't claim success from partial checks.
3. For an iteration update, report actual results and `VERIFY: DEFERRED` with
   the remaining work, even if all scoped checks passed. `VERIFY: LINT-ONLY`
   is only for the explicit lint-only choice. Name failures or unavailable tools;
   don't claim Done. Rerun a check only when its input changed or a failure was fixed.

### Fast-path — small, known change

One concern, known files (one or a few), no new module, shared API/token,
auth/network/persistence, schema, dependency, or layout change. Keep the plan
inline and skip graph construction. Confirm the scope: `classify.mjs` must print `CLASS: A`
or `CLASS: B` on the actual diff; other classes or expanded risk take the normal
flow. Fast-path shortens planning only; it does not drop gates when shipping.

## Phase 5b — Full mechanical verification

Use the class table in [QUALITY_GATE.md](QUALITY_GATE.md) and the detected
stack's **Verify** commands (`rtk` prefix). Class A: scoped lint if applicable;
B–E: stack build/typecheck/lint/tests as required by G2/G3. For server/schema,
run `rtk node .opencode/scripts/qa-api.mjs --dir <backend-dir>`. Reuse a run only
if it proves the same check on unchanged inputs. Classify again if the scope
changes. A failed/incomplete gate is a blocker unless explicitly waived where
permitted; do not present partial results as a release pass.

## Phase 6 — Full visual/device verification

A/B: no browser. C/D: use a production preview, run `qa-gate` and collect
class-specific G5 evidence from the live viewport policy; D also runs G6.
Point SPA render checks at the preview URL if assets are served by the app.
E: device/emulator evidence (G6b), no web render/performance gates. No second
verification prompt. Missing tooling or evidence = report unverified.

## Phase 7 — Review and hand off

For full verification, use `reviewer` for multi-file code diffs and changes to
auth, input, network, file I/O or dependencies, and for D/E. Resolve blockers
and audit evidence. An isolated logic fix with regression proof can self-review. Use
`ui-designer` for design audits, not to run the primary's release checks.

Report results with Gate 8's evidence; paste `GRAPH:` and `VERIFY-MODE:` from
preflight and validate with `rtk node .opencode/scripts/handoff.mjs <file>`.
A format PASS does not make the change Done. Report local `VERIFY: PASS` only
when the applicable local checks passed; preserve the CI requirement in G9.
Never claim unmeasured results or silently waive work. Do not commit unless asked.
