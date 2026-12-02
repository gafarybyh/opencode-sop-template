<!--
Project SOP template. Layout:

  my-app/
  ├── docs/                 PRD, STACK, features, ADR
  ├── src/ ...              code
  ├── AGENTS.md             this file (opencode reads it automatically)
  └── .opencode/            sops, agents, commands, skills, instructions, mcp, scripts

Fill PROJECT_NAME, then run /stack.
-->

# PROJECT_NAME — Agent Instructions

Routing table. Detailed procedures live in `.opencode/sops/`.

## Precedence

1. System prompt and user's direct instruction.
2. This file.
3. `.opencode/sops/*.md`.
4. `.opencode/skills/*/SKILL.md`.
5. Global `~/.config/opencode/AGENTS.md` (machine-wide always-on rules).

Lowest number wins. When a skill conflicts with `.opencode/sops/DESIGN_LAW.md`, the
SOP wins. Facts beat style: for modern web-platform behavior (APIs, accessibility,
performance, Baseline/fallbacks) the global `modern-web-guidance` skill is the
reference; `docs/DESIGN.md` and `DESIGN_LAW.md` still govern the project's visual
system and floor. If a guide's pattern breaks a `DESIGN_LAW.md` ban, the ban wins -
rewrite, do not adopt.

## Load order (by trigger, not all up front)

0. **`docs/`** — always first. Source of truth; beats every rule below.
1. `.opencode/STACK.md` — before any implementation. Missing -> `/stack`.
   New project blueprint -> `project-blueprint` skill (global).
2. `.opencode/sops/DEVELOPMENT.md` — before the first implementation step.
3. `.opencode/sops/CONTEXT.md` — before the first shell or context-mode call.
   Add `.opencode/sops/context/TROUBLESHOOTING.md` only when a tool errors.
4. `.opencode/sops/QUALITY_GATE.md` — before claiming done.
5. `.opencode/sops/DESIGN_LAW.md` — only if the task touches user-visible UI.
6. `.opencode/sops/STACKS.md` at Phase 0b, then **one** file in
   `.opencode/sops/stacks/`.

Load a SOP when its trigger fires. Do not preload all of them.

## Hard rules (never violate)

Machine-wide rules are owned by `~/.config/opencode/AGENTS.md` (source:
`.opencode/instructions/ALWAYS-ON.md`) and load in every session. Follow them;
they are not restated here to avoid drift: `i-have-adhd` output style (default
on, until "stop adhd mode"), automatic `graphify update .`, `rtk` prefix on every
shell command, context-mode routing, Windows PowerShell 5.1 shell rules. Full
ruleset: `ALWAYS-ON.md` and `.opencode/skills/i-have-adhd/SKILL.md`.

Project rules (owned here):

- **`docs/` is the source of truth.** Quote the requirement before writing code.
- **No library API from memory.** Verify against official docs fetched this
  session or existing repo code. If docs cannot be fetched, say so and stop.
- **graphify before grep.** If preflight reports a usable graph,
  `graphify query "<question>"` precedes `grep`. Follow `CONTEXT.md` §3 for guarded
  builds and updates; do not run raw `graphify update .`.
- **Detect, never assume, the stack.**
- **UI is not done without evidence.** Run `node .opencode/scripts/qa-gate.mjs`
  and paste its `PASS` line (exit 0) as proof of the design floor (G4); never
  claim done on a stale or skipped gate. Then capture screenshots for the
  class and project viewport policy (`QUALITY_GATE.md`, G5) via the Playwright
  CLI only after the user approves the browser pass.
- **A backend is not done without `qa-api.config.json`.** The moment you create or
  change a server (API/routes/DB) and no `qa-api.config.json` exists in that
  backend's root, create one **in the same change** (copy the starter in
  `.opencode/sops/stacks/_backend.md`): the start command, a ready path, and
  smoke entries for the 200, 400, 404 and 401 paths (drop the 401 row only when
  the API has no auth, and say so). Then run
  `node .opencode/scripts/qa-api.mjs --dir <backend-dir>` and paste its PASS
  line. No config = the backend gate cannot run = the API is unverified.
- **No code comments unless the user asks.**
- **No commit, no push, no PR unless the user asks.**
- **Never invent content.** No fake metrics, testimonials, logos, or images.
- **cwd is not guaranteed to be the project root.** Use absolute paths in
  `ctx_*` and shell when you are not sure the session is at the project root.
  Relative paths in the examples assume the project root.

## Routing table

| Task | Do this |
|---|---|
| Unclear stack / new session | `/stack` |
| New feature, multiple files | `/new-feature` |
| Feature taken to done | `/ship` |
| New page, landing, redesign | `/build-ui` (Hallmark) |
| Existing UI looks off | `/ui-audit` |
| Small fix, one file | Just do it, follow `QUALITY_GATE.md` |
| Architecture question | the `planner` subagent |
| Understand a feature | the `explore` subagent, or `graphify query` |
| Review before handoff | `reviewer` agent |
| Need a skill by description | list `.opencode/skills/` (project-local) |

Tool routing, `rtk` limits, and degraded-mode fallbacks:
`.opencode/sops/CONTEXT.md` and `.opencode/sops/context/TROUBLESHOOTING.md`.

## Design is not optional

Any user-visible change:

1. Load `.opencode/skills/hallmark` (new page) or `.opencode/skills/refactoring-ui` (existing UI).
2. Apply `.opencode/sops/DESIGN_LAW.md` — all three layers.
3. Verify the design floor with `node .opencode/scripts/qa-gate.mjs` (runs
   `sloplint --render`), then run the browser pass only if the Phase 4 verify
   checkpoint said "full verify" (do not ask again). Deferred/waived -> record
   `VERIFY: DEFERRED` / `VERIFY: WAIVED <reason>`.

Enforcement: a pre-commit hook (`.opencode/scripts/install-git-hooks.ps1`) blocks
stale UI/backend evidence, and CI (`.opencode/ci/qa-gate.yml`) backs the mechanical
gates (G2, G3b, G4, G6). G5 screenshots remain reviewer-audited because CI cannot
judge visual evidence. The full gate set is **G0-G9** (plus G3b, G6b) — defined
only in `.opencode/sops/QUALITY_GATE.md`; never enumerate it from memory.

The 16-item floor is non-waivable. The concrete ban table is match-and-refuse.

## Definition of done

`.opencode/sops/QUALITY_GATE.md` is the single source of truth for every gate;
do not restate thresholds elsewhere. Done = every applicable gate passed or
explicitly waived with a user-accepted reason. The **change class** sets which
gates apply and is **computed, not guessed** — run `node .opencode/scripts/classify.mjs`
at Phase 3 and paste its `CLASS:` line. The hook enforces stale UI/backend
evidence; CI backs G2/G3b/G4/G6. G5 screenshots are declared and audited at
review — so the class must match the diff, not dodge it.

Handoff carries these tokens (checked by `node .opencode/scripts/handoff.mjs <file>`):
`CLASS:`, `VERIFY:`, `GRAPH:` (from `preflight.mjs`), `DELEGATION:` — plus the
five sections (what works, how to see it, what is not done, risks, next action).
A handoff that does not pass `handoff.mjs` is not Done.

## Communication

Shaped by `i-have-adhd` (default on, until "stop adhd mode"); the full ruleset
lives in `.opencode/skills/i-have-adhd/SKILL.md`. Invoke `/i-have-adhd` to reload.

## Where things live

| Path | Contents |
|---|---|
| `.opencode/sops/` | Seven procedures (`DEVELOPMENT`, `DESIGN_LAW`, `QUALITY_GATE`, `CONTEXT`, `STACKS`, `EVAL`, `SUBAGENT_BRIEF`) + `stacks/` + `context/` |
| `.opencode/agents/` | `develop`, `ui-designer`, `reviewer`, `planner`, `explore` |
| `.opencode/commands/` | `/ship`, `/new-feature`, `/ui-audit`, `/build-ui`, `/stack`, `/i-have-adhd` |
| `.opencode/skills/` | hallmark, refactoring-ui, design-taste, i-have-adhd, design-md |
| `.opencode/instructions/` | `ALWAYS-ON.md` (source for the global always-on file) |
| `.opencode/plugins/` | `graphify-auto-update.js`, `qa-gate-guard.js` |
| `.opencode/mcp/` | MCP rationale, snippet, install steps |
| `.opencode/scripts/` | Setup, copy, install helpers |
| `.opencode/STACK.md` | Written by `/stack` |

Project documents live in `docs/` and are authoritative.
