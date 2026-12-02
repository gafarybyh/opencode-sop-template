# OpenCode SOP Template

![opencode 2.x](https://img.shields.io/badge/opencode-2.x-3b82f6)
![platform](https://img.shields.io/badge/platform-Windows%20PowerShell%205.1-012456)
![license](https://img.shields.io/badge/license-see%20Credits-lightgrey)

A portable `.opencode/` folder plus one `AGENTS.md`. Copy both into a project and
the agent knows how to build web apps **without producing AI slop** — it reads the
project docs first, detects the real stack, follows a phased procedure, and proves
its work with a linter, screenshots, and hard quality gates.

Built for **opencode 2.x**; works with any agent that reads `AGENTS.md` + `SKILL.md`.
The SOP text is portable; the install scripts are **Windows PowerShell 5.1** only.

---

## Contents

- [Features](#features)
- [Token efficiency: context-mode and ALWAYS-ON](#token-efficiency-context-mode-and-always-on)
- [Quick start](#quick-start)
- [What gets installed](#what-gets-installed)
- [Repository layout](#repository-layout)
- [What is inside](#what-is-inside)
- [How it works](#how-it-works)
- [Verify](#verify)
- [Requirements](#requirements)
- [Good to know](#good-to-know)
- [Credits and licenses](#credits-and-licenses)

---

## Features

- **Docs-first, detect-second.** The project documents in `docs/` are the source
  of truth; the stack is detected from real manifests, never assumed.
- **Phased procedure (0a → 7).** Requirements → detect → understand → spec → plan
  → build → mechanical verify → visual verify → review. Each phase has an exit
  condition.
- **Evidence, not adjectives.** Done means the gates for the declared class pass:
  `qa-gate` PASS (`sloplint`), screenshots per class and project viewport policy,
  and LCP < 2.5 s / CLS < 0.1 for class D — not "looks good". Classes A/B and
  native class E substitute their own gates (see `QUALITY_GATE.md`).
- **Anti-slop design floor.** A deterministic linter (`sloplint`) plus a 151-rule
  design rulebook and a concrete ban catalogue.
- **Small context, on demand.** `AGENTS.md` is a thin router; detailed SOPs and
  skills load only when their trigger fires — no dumping every rule up front.
- **One primary, four specialists.** `develop` is the primary implementer; it
  delegates to the `ui-designer`, `reviewer`, `planner`, and `explore` subagents —
  each with the right permissions (reviewers and explore cannot edit).
- **Verify checkpoint, not blind verify.** After Phase 4 the agent asks once per
  task: full verify / skip (defer) / lint-only. Persisted in `.opencode/verify-mode`
  (one word, default `ask`); the handoff records `VERIFY: PASS | DEFERRED |
  LINT-ONLY | WAIVED`.
- **Two-layer install.** The SOP is copied per project; machine tools, plugins
  and MCP servers are installed once per PC.
- **Token-minimal by design.** `context-mode` routes analysis through a sandbox so
  the agent reads answers, not raw output, and `rtk` filters every shell command —
  see [Token efficiency](#token-efficiency-context-mode-and-always-on).
- **Low-noise output (`i-have-adhd`, always-on).** Answers lead with the next
  action, multi-step work is numbered, state is restated each turn, and preamble /
  closers are cut — less to read and fewer tokens. Switch off with "stop adhd mode".
- **Always-on discipline.** A machine-wide `ALWAYS-ON.md` enforces context-mode,
  `rtk`, quiet graph updates, and the low-noise output above in every session.

---

## Token efficiency: context-mode and ALWAYS-ON

This template is built to **keep the context window small** — the model's attention
is the scarcest resource, and a bloated context is how agents get expensive and
sloppy. Two pieces do the work, and both are **mandatory**, not optional tips.

### `context-mode` — read answers, not raw output

`context-mode` is a plugin that runs work in a sandbox and returns only what you
need, instead of dumping whole files and command output into the conversation.

| Instead of | Use | Why |
|---|---|---|
| `Read` a whole file to analyse it | `ctx_execute(file: path)` | Only the derived answer enters context |
| 20 separate shell calls | one `ctx_batch` | One round trip; output filtered to the `queries` keywords |
| `curl`/`wget` a page | `ctx_index` then `ctx_search` | Fetch once, query many times |
| Pasting a big report | write it to a file | Report the path + one line, not the body |

### `rtk` — filter every shell command

Every shell command is prefixed with `rtk`, a wrapper that filters command output
by 60–90 % (and passes through when it has no filter). Same information, a fraction
of the tokens.

### `ALWAYS-ON.md` — the machine-wide floor

`.opencode/instructions/ALWAYS-ON.md` is copied to `~/.config/opencode/AGENTS.md`
so it loads in **every session, every project**. It enforces, without being asked:

- **context-mode routing** — sandbox analysis, batched reads, indexed web fetches.
- **`rtk` prefix** on every shell command.
- **Quiet graph updates** — `graphify update .` runs automatically after edits, and
  its output is never printed into chat.
- **Low-noise output** — the `i-have-adhd` skill is always-on: answer-first, no
  preamble, numbered steps, state restated. Switch off with "stop adhd mode".

> **Why it matters.** A coding agent already holds a codebase in context. Every raw
> file dump and unfiltered command competes with the code for the model's finite
> attention. Filtering at the tool boundary is cheaper and more accurate than
> summarising after the fact. Full rationale: `.opencode/mcp/README.md` and
> `.opencode/sops/CONTEXT.md`.

> **Editing it? Re-sync the machine copy.** The global file is a *copy* of
> `.opencode/instructions/ALWAYS-ON.md`. After you change the source, run
> `Setup.bat machine` (or `bootstrap-windows.ps1`) to refresh
> `~/.config/opencode/AGENTS.md`. `check-setup.ps1` warns when the two drift apart.

---

## Quick start

Double-click **`Setup.bat`**. One menu does everything: install the machine layer,
copy the SOP into a project, check what is missing, or open the project in opencode.

```powershell
Setup.bat                          # interactive menu
Setup.bat setup "C:\dev\my-app"    # full setup, no prompts
Setup.bat machine                  # machine layer only
Setup.bat copy  "C:\dev\my-app"    # copy the SOP into a project
Setup.bat status                   # check what is present
```

The menu is a console UI, so it works over RDP and in terminals without a desktop.
When a desktop is available it opens a folder picker for the destination.

The two halves can also run separately:

```powershell
# Machine layer only (once per PC)
powershell -NoProfile -ExecutionPolicy Bypass -File ".\.opencode\scripts\bootstrap-windows.ps1"

# Project copy only
powershell -NoProfile -ExecutionPolicy Bypass -File ".\.opencode\scripts\copy-to-project.ps1" -Destination "C:\path\to\new-project"
```

Finally, replace `PROJECT_NAME` in `AGENTS.md` before the first real task.

In Phase 1, the agent checks the root `.graphifyignore` against the project layout,
updates the exclusions, then removes the `TEMPLATE STARTER` marker. It runs:

```powershell
rtk node .opencode/scripts/preflight.mjs --build
```

The preflight script and auto-update plugin share the same check. Neither runs
Graphify if `.graphifyignore` is missing, unreadable, has no exclusion patterns,
or still has the starter marker. For a manual refresh of an existing graph, use
`rtk node .opencode/scripts/preflight.mjs --update` instead of the raw CLI.

If an old graph still contains excluded files, move `graphify-out/` outside the
project as a backup before running `--build` again. `--build` does not replace an
existing graph.

---

## What gets installed

Two layers, split so each fact lives in exactly one place.

| Layer | What it contains | Installed by |
|---|---|---|
| **Per project** | the SOP: `sops/`, `agents/`, `commands/`, `skills/`, `instructions/`, `plugins/graphify-auto-update.js`, `AGENTS.md`, `.gitignore` | `copy-to-project.ps1` |
| **Per machine** (`~/.config/opencode`) | MCP servers (`chrome-devtools`, optional `tavily`), package plugins (`context-mode`), the global `AGENTS.md`, the `SHELL` env var, CLI tools (`opencode`, `rtk`, `graphify`, `playwright-cli`), global skills (`project-blueprint`, `modern-web-guidance`, `doc-coauthoring` from `.opencode/global-skills/`) | `bootstrap-windows.ps1` |

MCP servers and package plugins are deliberately **not** copied into projects: one
machine-wide definition serves every project. To add an MCP server, edit the global
config, not the template.

---

## Repository layout

```
opencode-template/
├── Setup.bat          <- the one door; stays here, never copied
├── AGENTS.md          <- the routing table that gets copied
├── .gitignore         <- single source of truth, copied into projects
├── README.md          <- this file
└── .opencode/         <- the SOP: sops, agents, commands, skills, global-skills, scripts
```

A project after copying:

```
my-app/
├── docs/              your documents (PRD, STACK, features, ADR)
├── src/ ...           code
├── AGENTS.md          the only setup file at the root
├── .gitignore         copied from the template, covers generated files
└── .opencode/         everything else
```

---

## Plan before coding with Project Blueprint

Invoke the global `project-blueprint` skill in the target project. Examples:

- **Compact (default):** "Buat PRD ringkas untuk katalog roti. Pelanggan buka dari HP dan laptop. Tidak perlu akun atau pembayaran."
- **Selected:** "Perbarui PRD dan buat alur pengguna saja."
- **Full:** "Buat blueprint lengkap untuk sistem pesanan, stok, dan dashboard admin."

Compact starts with one document. Full can add technical requirements, user
flow, design brief, backend schema, and a split implementation plan as needed.
Review and approve the scope before coding. To refresh a previously installed
Windows machine copy of the skill, run `Setup.bat machine` from this template.

## Web viewport policy

Declare supported devices in `docs/PRD.md`. If the web project explicitly
supports desktop only, commit `docs/qa-viewports.json` with the agreed minimum
CSS viewport width (integer from 1024 to 1440), for example:

```json
{"mode":"desktop-only","minWidth":1280}
```

With no policy file, or with `{"mode":"responsive"}`, existing responsive checks
stay intact. Missing or vague requirements never opt out of mobile checks.
`/stack` reports the effective scope. `qa-gate` and `qa-perf` read the same file
locally and in CI; an invalid file blocks both. Use `qa-viewports.mjs` for the
G5 screenshot list. Stage policy changes with fresh G4 evidence; a PASS from
another policy cannot satisfy the hook. Native checks and verification timing
are unchanged.

## What is inside

| Path | What it is |
|---|---|
| `Setup.bat` | One-door setup menu (stays in the template, not copied) |
| `AGENTS.md` | Routing table and hard rules; opencode reads it automatically |
| `.gitignore` | Single source of truth for what must never be committed |
| `.opencode/sops/` | Seven procedures (`DEVELOPMENT`, `DESIGN_LAW`, `QUALITY_GATE`, `CONTEXT`, `STACKS`, `EVAL`, `SUBAGENT_BRIEF`) + `stacks/` (one file per stack) + `context/TROUBLESHOOTING.md` |
| `.opencode/agents/` | `develop` (primary) plus `ui-designer`, `planner`, `reviewer`, `explore` (subagents) |
| `.opencode/commands/` | `/stack`, `/new-feature`, `/ship`, `/build-ui`, `/ui-audit`, `/i-have-adhd` |
| `.opencode/skills/hallmark` | Anti-slop design skill with a deterministic linter (`sloplint.mjs`) |
| `.opencode/skills/refactoring-ui` | 151-rule design rulebook distilled from *Refactoring UI* |
| `.opencode/skills/design-taste` | Ban catalogue, motion, interaction states, OKLCH colour |
| `.opencode/skills/i-have-adhd` | Answer-first output shaping |
| `.opencode/skills/design-md` | Google DESIGN.md design-system file (tokens + prose), verified with `@google/design.md` |
| `.opencode/global-skills/project-blueprint/` | Global `project-blueprint` skill: writes a compact PRD by default, selected planning docs on request, or a full linked blueprint under `docs/`. Installed by `bootstrap-windows.ps1`, never copied to a project |
| `.opencode/global-skills/modern-web-guidance/` | Global `modern-web-guidance` skill (GoogleChrome, Apache-2.0): keeps the agent on current web best practices (APIs, a11y, performance, Baseline/fallbacks). Thin SKILL.md; the `modern-web-guidance` npm package serves the guides offline via `npx`. Installed by `bootstrap-windows.ps1`, never copied to a project |
| `.opencode/global-skills/doc-coauthoring/` | Global `doc-coauthoring` skill: co-author docs with a Fresh Claude reader test. Installed by `bootstrap-windows.ps1`, never copied to a project |
| `.opencode/instructions/ALWAYS-ON.md` | Source for the global always-on file (`~/.config/opencode/AGENTS.md`) |
| `.opencode/plugins/graphify-auto-update.js` | Runs `graphify update .` after edits (debounced, flushed on idle) |
| `.opencode/plugins/qa-gate-guard.js` | Prepends a one-line reminder to run `qa-gate` before claiming a UI done (same echo mechanism as graphify; silent when the gate is fresh and clean) |
| `.opencode/mcp/` | Why these MCP servers, the config snippet, install steps |
| `.opencode/scripts/` | Install (via `Setup.bat`) + quality gates (`qa-gate`, `qa-perf`, `qa-api`, `eval-*`) + model-independent gates (`classify` → class A-E, `preflight` → `GRAPH:`/`VERIFY-MODE:` tokens, `handoff` → Gate 8 token check) + hooks. List lengkap di folder. |
| `.opencode/ci/` | `qa-gate.yml` — CI backstop for G2 build/test, G3b API, G4 design, G6 perf/a11y, and release SBOM |
| `eval/` | Trial results for the compliance eval (`.opencode/sops/EVAL.md`); create with `node .opencode/scripts/eval-score.mjs --init`. Per-machine, gitignored |

---

## How it works

### The procedure

The agent follows `.opencode/sops/DEVELOPMENT.md`, phase by phase. Each phase has an
exit condition; the agent may not skip an unmet exit.

| Phase | Goal |
|---|---|
| 0a | Read the project documents in `docs/` and quote the requirement |
| 0b | Detect the stack, write `.opencode/STACK.md`, load one stack file |
| 1 | Understand the codebase (`graphify query`, read siblings and tests) |
| 2–3 | Spec and plan (only for >1 file or >1 concern) |
| 4 | Build — data/types → logic → UI shell → UI polish. **Then the verify checkpoint: full / skip / lint-only (once per task)** |
| 5 | Mechanical verify — build, typecheck, lint, tests (skipped when deferred) |
| 6 | Visual verify — `qa-gate` (`sloplint --render`), screenshots, a11y, LCP/CLS |
| 7 | Independent review and handoff |

```mermaid
flowchart LR
    subgraph Machine[Machine layer - once per PC]
        BP[bootstrap-windows.ps1]
        BP --> OC[opencode + rtk + graphify]
        BP --> PLG[context-mode plugin]
        BP --> MCP1[chrome-devtools MCP]
        BP --> CLI[playwright-cli]
        BP --> GS[global skills]
    end
    subgraph Project[Project layer - per project]
        CP[copy-to-project.ps1]
        CP --> SOP[.opencode/sops + agents]
        CP --> CMD[commands]
        CP --> SK[skills]
    end
    U[User request] --> D[develop PRIMARY<br/>owns phases + evidence]
    D --> P[Phase 1-3 spec plan]
    P --> B[Phase 4 build]
    B --> CP2{Checkpoint}
    CP2 -- skip --> B
    CP2 -- full --> M[Phase 5 mechanical]
    M --> V[Phase 6 visual class C/D]
    V --> R[Phase 7 review + handoff]
    D -.-> PL[planner subagent<br/>spec tickets readonly]
    D -.-> EX[explore subagent<br/>codebase map readonly]
    D -.-> UD[ui-designer subagent<br/>audit UI token-locked]
    D -.-> RV[reviewer subagent<br/>security review readonly]
    D -.-> SUB["SUBAGENT_BRIEF.md<br/>5-line brief + return format"]
```

Subagents start with fresh context. They do not read the full SOP — the primary
sends a 5-line brief (context, scope, class, checkpoint, return shape) and the
light standard in `.opencode/sops/SUBAGENT_BRIEF.md`. They return raw evidence
only; the primary decides `VERIFY:`. Primary agent always uses context-mode
routing (`ctx_execute`, `ctx_batch`, `ctx_search`) so large output is analyzed
in the sandbox, never dumped into the chat. Subagents try `ctx_*` first, but
if it is unavailable in the spawn runtime they fall back to Read/Grep/Glob and
report it in evidence (verified 2026-11-27: primary proven, subagent best-effort).

### Agents

| Agent | Mode | Job |
|---|---|---|
| `develop` | primary | Implementation; owns the phases and the evidence |
| `ui-designer` | subagent | Visual direction, audit, and the design system |
| `planner` | subagent | Spec and tracer-bullet tickets (read-only) |
| `reviewer` | subagent | Code and security review, high-confidence findings only (read-only) |
| `explore` | subagent | Codebase map: files, patterns, entry points (read-only) |

### Commands

Every command is a Markdown file in `.opencode/commands/`. Type `/` in opencode to
pick one. Routing is fixed per command:

| Command | Runs as |
|---|---|
| `/stack` | `develop` (primary) |
| `/new-feature` | `develop` (primary) |
| `/ship` | `develop` (primary) |
| `/build-ui` | `ui-designer` (subagent) |
| `/ui-audit` | `ui-designer` (subagent) |
| `/i-have-adhd` | output style (any agent) |

`develop` owns the main flow (`/stack`, `/new-feature`, `/ship`); the UI commands
(`/build-ui`, `/ui-audit`) route to the `ui-designer` subagent instead.

#### What each command does

- **`/stack`** — Detect the project stack, write `.opencode/STACK.md`, and report
  which MCP servers and skills apply. *Use it* at the start of a session, when the
  stack is unclear, or after switching projects.
- **`/new-feature`** — Run the structured feature workflow: explore the codebase,
  clarify with a short question list, design, implement, then review. *Use it*
  instead of diving straight into code when a feature touches multiple files.
- **`/ship`** — Take a feature all the way to done: detect stack, plan, build,
  verify mechanically, verify visually with screenshots, then review. Ends with the
  gate table (build, typecheck, lint, tests, sloplint, screenshots, a11y, LCP/CLS).
- **`/build-ui`** — Build or redesign a page with the Hallmark anti-slop skill: pick
  a direction, build the hero first, lint in a real browser, then expand. *Use it*
  for new pages, landing pages, and redesigns that must not look AI-generated.
- **`/ui-audit`** — Audit existing UI for slop, hierarchy, spacing, type, colour,
  a11y, and performance, with real screenshots at four viewports; reports findings
  ranked by severity. *Use it* when a UI looks off or before shipping a page.
- **`/i-have-adhd`** — Switch the session to answer-first, low-noise output
  (numbered steps, state restated, no preamble). Persists until "stop adhd mode".

> **Only `develop` is a primary agent**, so it is the only project agent the Tab
> switcher cycles to (alongside opencode's built-in `build`). `ui-designer`,
> `planner`, `reviewer`, and `explore` are **subagents** — they run when a command
> routes to them or when `develop` delegates, not via Tab. opencode's default
> agent is `build`, not `develop`; start with `@develop` or press Tab to switch.

### Quality gates

`.opencode/sops/QUALITY_GATE.md` is the definition of done: requirement
traceability, correctness, build/typecheck/lint/tests, design floor, visual
evidence, a11y and performance, review, and handoff. Gates are **risk-proportional**:
declare the change class (A-E in its triage table) and run only that class's
gates. Every gate passes or is **explicitly waived with a user-accepted reason** —
a waived gate is never reported as passed.

UI changes are also gated **mechanically**, not just by discipline: `qa-gate`
writes `.opencode/gate-status.json`; a pre-commit hook
(`.opencode/scripts/install-git-hooks.ps1`) blocks the commit, and CI
(`.opencode/ci/qa-gate.yml`) blocks push/PR when UI or backend evidence is stale.
`copy-to-project.ps1` installs both into a new project (hook via
`core.hooksPath`, workflow into `.github/workflows/`); to (re)install by hand:
`powershell -NoProfile -ExecutionPolicy Bypass -File .opencode/scripts/install-git-hooks.ps1`.

`qa-gate`'s render tier needs Chrome **and** `puppeteer-core`
(`npm i -g puppeteer-core`). Without them `qa-gate` exits 3 (INCOMPLETE), never a
false PASS. `--static` is an explicit, recorded waiver — and the pre-commit hook
refuses a static-only gate on a UI commit, so a waiver can't become a bypass.

---

## Verify

```powershell
powershell -NoProfile -ExecutionPolicy Bypass -File ".\.opencode\scripts\check-template.ps1"
```

Expected: `failures: 0   warnings: 0` and `Template smoke test passed.`

```powershell
opencode plugin list
```

Expected: `graphify-auto-update` listed as `local` (a `-` in the ID column means the
plugin failed to load — check `opencode debug paths log`).

> The first `opencode` call after a copy may print `No plugins found` because the
> config watcher has not scanned the new folder yet. Run it a second time.

---

## Requirements

| Need | Notes |
|---|---|
| **opencode 2.x** | The plugin API target |
| **Windows PowerShell 5.1** | The install scripts are Windows-only |
| Node 18+, npm 9+, Git | Installed/checked by `bootstrap-windows.ps1` |
| Chrome | Used by `chrome-devtools` MCP and `sloplint --render` |
| `rtk`, `graphify`, `playwright-cli` | CLI tools installed by `bootstrap-windows.ps1` |

The **SOP text is OS-agnostic**; only the install scripts assume Windows.

---

## Good to know

- **Two `AGENTS.md` files.** opencode loads `~/.config/opencode/AGENTS.md` (every
  session, machine-wide) **and** `<project>/AGENTS.md` (this project). They are
  combined, not overridden. The global file is a copy of
  `.opencode/instructions/ALWAYS-ON.md`; the scripts write and verify it.
- **Two graphify plugins, not duplicates.** The global `graphify.js` reminds the
  agent to query the graph instead of grepping; the project
  `graphify-auto-update.js` runs `graphify update .` after edits. They load from
  different `.opencode/plugins/` directories, so there is no double-load.
- **Local plugin API.** `.opencode/plugins/graphify-auto-update.js` default-exports
  `{ id, setup(ctx) }` and imports **no** opencode package (a plain file in
  `.opencode/plugins/` cannot resolve `@opencode/plugin`). Do not add
  `import { Plugin } from "@opencode/plugin"` to a local plugin.
- **What to commit.** Commit the whole `.opencode/` if the team shares the SOP.
  Never commit the detected stack, dependencies, or build output:

  ```
  node_modules/
  .opencode/STACK.md
  .opencode/node_modules/
  graphify-out/
  ```

  `copy-to-project.ps1` copies `.gitignore` into each project and only appends
  missing entries — your rules are never removed or reordered.

---

## The rules that make it not-slop

1. **`docs/` first, detect second.** Read the documents, then detect the stack.
2. **One source of truth per fact.** No duplicated definitions across `docs/`,
   the SOP, and `AGENTS.md`.
3. **Verify in a real browser.** A screenshot and a passing test are evidence;
   "looks right" is not.
4. **No AI slop.** No gradients on flat surfaces, emoji as icons,
   rounded-everything, five shadows, or a hero on every page.

---

## Credits and licenses

This template vendors third-party skills and builds on several tools. Each keeps
its own license; see the `LICENSE`/`NOTICE` files inside the relevant
`.opencode/skills/<name>/` folder.

| Project | Author | License |
|---|---|---|
| Hallmark | Nutlope / Together AI | MIT |
| i-have-adhd | ayghri | MIT |
| design-md | Google Labs (google-labs-code) | Apache-2.0 |
| modern-web-guidance | GoogleChrome | Apache-2.0 (code) / CC-BY-4.0 (guides) |
| context-mode | mksglu | MIT |
| RTK | rtk-ai | see package |
| graphify | Graphify-Labs | see package |
| Playwright CLI | Microsoft | Apache-2.0 |
| Chrome DevTools MCP | Google | Apache-2.0 |

Install via `Setup.bat`. MCP rationale in `.opencode/mcp/README.md`.
