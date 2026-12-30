# OpenCode SOP Template

![opencode 2.x](https://img.shields.io/badge/opencode-2.x-3b82f6)
![platform](https://img.shields.io/badge/platform-Windows%20PowerShell%205.1-012456)
![license](https://img.shields.io/badge/license-see%20Credits-lightgrey)
[![docs](https://img.shields.io/badge/docs-visual%20guide-c9a35b)](https://gafarybyh.github.io/opencode-sop-template/)

A portable `.opencode/` folder plus one `AGENTS.md`. Copy both into a project and
the agent knows how to build web apps **without producing AI slop** - it reads the
project docs first, detects the real stack, follows a phased procedure, and proves
its work with a linter, screenshots, and hard quality gates.

**Visual documentation (EN / ID):** <https://gafarybyh.github.io/opencode-sop-template/> -
how the rules, phases, gates, and frontend art direction fit together. Source:
[`docs/index.html`](docs/index.html) (GitHub Pages, `main` branch `/docs`).

Built for **opencode 2.x**; works with any agent that reads `AGENTS.md` + `SKILL.md`.
The SOP text is portable; the install scripts are **Windows PowerShell 5.1** only.

---

## Contents

- [Features](#features)
- [Token efficiency: context-mode and ALWAYS-ON](#token-efficiency-context-mode-and-always-on)
- [Quick start](#quick-start)
- [Daily workflow](#daily-workflow)
- [Verification modes](#verification-modes)
- [What gets installed](#what-gets-installed)
- [Repository layout](#repository-layout)
- [Plan before coding with Project Blueprint](#plan-before-coding-with-project-blueprint)
- [Web viewport policy](#web-viewport-policy)
- [What is inside](#what-is-inside)
- [How it works](#how-it-works)
- [Verify the template](#verify-the-template)
- [Requirements](#requirements)
- [Good to know](#good-to-know)
- [Credits and licenses](#credits-and-licenses)

---

## Features

- **Docs-first, detect-second.** The project documents in `docs/` are the source
  of truth; the stack is detected from real manifests, never assumed.
- **Phased procedure (0a -> 7).** Requirements -> detect -> understand -> spec -> plan
  -> build -> mechanical verify -> visual verify -> review. Each phase has an exit
  condition.
- **Evidence, not adjectives.** Done means the gates for the declared class pass:
  `qa-gate` PASS for web UI, G5 browser/visual evidence by risk, and LCP < 2.5 s /
  CLS < 0.1 for class D - not "looks good". Save screenshots only when useful
  or required. See `QUALITY_GATE.md` for applicability across A-E.
- **Anti-slop design floor.** A deterministic linter (`sloplint`) plus a 151-rule
  design rulebook and a concrete ban catalogue.
- **Clean-code structure floor.** `CODE_QUALITY.md` defines size budgets,
  one-responsibility-per-file and reuse rules; `code-health.mjs` turns the
  budgets (file 300/500 lines, function 40/80) into a PASS/FAIL check on
  changed source files, so a godfile fails Gate 1 instead of being a style opinion.
- **Small context, on demand.** `AGENTS.md` is a thin router; detailed SOPs and
  skills load only when their trigger fires - no dumping every rule up front.
- **One primary, four specialists.** `develop` is the primary implementer; it
  delegates to the `ui-designer`, `reviewer`, `planner`, and `explore` subagents -
  each with the right permissions (reviewers and explore cannot edit).
- **Two-speed verification.** Default `fast`: scope checks to a coherent change
  without prompting; report `VERIFY: DEFERRED` for remaining checks. `/ship` runs
  all applicable gates without changing the saved `.opencode/verify-mode`.
  Existing local `auto`, `ask` and `off` preferences remain valid for coding.
- **Two-layer install.** The SOP is copied per project; machine tools, plugins
  and MCP servers are installed once per PC.
- **Token-minimal by design.** `context-mode` routes analysis through a sandbox so
  the agent reads answers, not raw output, and `rtk` filters every shell command -
  see [Token efficiency](#token-efficiency-context-mode-and-always-on).
- **Low-noise output (`i-have-adhd`, always-on).** Answers lead with the next
  action, multi-step work is numbered, state is restated each turn, and preamble /
  closers are cut - less to read and fewer tokens. Switch off with "stop adhd mode".
- **Always-on discipline.** A machine-wide `ALWAYS-ON.md` enforces context-mode,
  `rtk`, quiet graph updates, and the low-noise output above in every session.

---

## Token efficiency: context-mode and ALWAYS-ON

This template is built to **keep the context window small** - the model's attention
is the scarcest resource, and a bloated context is how agents get expensive and
sloppy. Two pieces do the work, and both are **mandatory**, not optional tips.

### `context-mode` - read answers, not raw output

`context-mode` is a plugin that runs work in a sandbox and returns only what you
need, instead of dumping whole files and command output into the conversation.

| Instead of | Use | Why |
|---|---|---|
| `Read` a whole file to analyse it | `ctx_execute(file: path)` | Only the derived answer enters context |
| 20 separate shell calls | one `ctx_batch` | One round trip; output filtered to the `queries` keywords |
| `curl`/`wget` a page | `ctx_index` then `ctx_search` | Fetch once, query many times |
| Pasting a big report | write it to a file | Report the path + one line, not the body |

### `rtk` - filter every shell command

Every shell command is prefixed with `rtk`, a wrapper that filters command output
by 60-90 % (and passes through when it has no filter). Same information, a fraction
of the tokens.

### `ALWAYS-ON.md` - the machine-wide floor

`.opencode/instructions/ALWAYS-ON.md` is copied to `~/.config/opencode/AGENTS.md`
so it loads in **every session, every project**. It enforces, without being asked:

- **context-mode routing** - sandbox analysis, batched reads, indexed web fetches.
- **`rtk` prefix** on every shell command.
- **Quiet graph updates** - `graphify update .` runs automatically after edits, and
  its output is never printed into chat.
- **Low-noise output** - the `i-have-adhd` skill is always-on: answer-first, no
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

Replace `PROJECT_NAME` in `AGENTS.md`, open OpenCode in the destination folder,
and select **`develop`** as your primary agent. Use `/stack` if the stack is not
recorded or has changed. In an empty project, agree on the stack and authorize
scaffolding first; `/stack` does not guess a framework.

## Daily workflow

Keep **`develop`** selected. Describe your work in chat; **`fast` is a mode, not a
slash command**.

| What you want | What to type |
|---|---|
| Implement or revise something | "Reject negative stock quantities." |
| Plan a feature that spans several files | `/new-feature` (optional) |
| Verify the final diff before handoff | `/ship` or "Run full verification." |

For example, build a grocery store's product list and add-product form, revise
both in chat, then run `/ship` when that feature is ready to verify. You do not
need to wait until the entire app is finished.

## Verification modes

The project reads its local preference from `.opencode/verify-mode`. The file
contains one word and is gitignored. Missing or invalid values default to `fast`;
updating the template does not replace a saved preference.

| Mode | Behavior during ordinary coding |
|---|---|
| `fast` (default) | Review the diff and run supported scoped lint, syntax, type or related tests once per coherent change, without prompting. Report unchecked gates as `VERIFY: DEFERRED`. |
| `auto` | Run full verification for the final diff without prompting. |
| `ask` | Ask once whether to run full checks, defer, or run scoped lint only. |
| `off` | Skip ordinary verification only with explicit written acceptance and a reason; otherwise defer. |

`/ship` runs full, class-specific verification regardless of the saved mode. It
neither changes the preference nor commits, pushes, or deploys. A scoped pass is
not a release pass; the pre-commit hook and CI checks still apply. See
[Development SOP](.opencode/sops/DEVELOPMENT.md) for when checks run and
[Quality Gate](.opencode/sops/QUALITY_GATE.md) for what evidence is required.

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
|-- Setup.bat          <- the one door; stays here, never copied
|-- AGENTS.md          <- the routing table that gets copied
|-- .gitignore         <- single source of truth, copied into projects
|-- README.md          <- this file
|-- docs/              <- GitHub Pages visual documentation (index.html)
`-- .opencode/         <- the SOP: sops, agents, commands, skills, global-skills, scripts
```

A project after copying:

```
my-app/
|-- docs/              your documents (PRD, STACK, features, ADR)
|-- src/ ...           code
|-- AGENTS.md          the only setup file at the root
|-- .gitignore         copied from the template, covers generated files
`-- .opencode/         everything else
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

UI scope records an art direction before any layout: a register, a visual
concept, and decisions for composition, type voice, colour, shape and surface,
iconography and one distinctive element, in `docs/DESIGN.md` Sec. 1 (or
`DESIGN_BRIEF.md` Sec. 8 when a brief is requested). The build then has to match
that direction, not only render.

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
G5 visual check widths when applicable. Stage policy changes with fresh G4
evidence; a PASS from another policy cannot satisfy the hook. Native checks and verification timing
are unchanged.

## What is inside

| Path | What it is |
|---|---|
| `Setup.bat` | One-door setup menu (stays in the template, not copied) |
| `AGENTS.md` | Routing table and hard rules; opencode reads it automatically |
| `.gitignore` | Single source of truth for what must never be committed |
| `.opencode/sops/` | Nine procedures (`DEVELOPMENT`, `DESIGN_LAW`, `QUALITY_GATE`, `CODE_QUALITY`, `CONTEXT`, `STACKS`, `EVAL`, `SUBAGENT_BRIEF`, `RELEASE`) + `stacks/` (one file per stack) + `context/TROUBLESHOOTING.md` |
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
| `.opencode/plugins/qa-gate-guard.js` | Reminds the agent about missing or stale UI evidence in `auto` and `ask`; stays quiet in `fast` and `off`. Does not run QA or replace the hook. |
| `.opencode/mcp/` | Why these MCP servers, the config snippet, install steps |
| `.opencode/scripts/` | Install (via `Setup.bat`) + quality gates (`qa-gate`, `qa-perf`, `qa-api`, `code-health`, `eval-*`) + model-independent gates (`classify` -> class A-E, `preflight` -> `GRAPH:`/`VERIFY-MODE:` tokens, `handoff` -> Gate 8 token check) + hooks. List lengkap di folder. |
| `.opencode/ci/` | `qa-gate.yml` - CI backstop for G2 build/test, G3b API, G4 design, G6 perf/a11y, and release SBOM |
| `eval/` | Trial results for the compliance eval (`.opencode/sops/EVAL.md`); create with `node .opencode/scripts/eval-score.mjs --init`. Per-machine, gitignored |

---

## How it works

### The procedure

The [Development SOP](.opencode/sops/DEVELOPMENT.md) owns the phase details.
`develop` grounds the request in project docs (or your brief), detects the stack
from manifests, and plans only as much as the change needs.

```mermaid
flowchart LR
    U["Request to develop"] --> P["Ground, plan, and implement"]
    P --> Q{"Verification decision"}
    Q -->|Fast by default| F["Scoped checks; report what is deferred"]
    F -->|More edits| P
    Q -->|Full verification| V["Run gates for the final diff"]
    S["/ship"] --> V
    V --> H["Review as required and report evidence"]
```

Subagents start with fresh context. They do not read the full SOP - the primary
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

- **`/stack`** - Detect the project stack, write `.opencode/STACK.md`, and report
  which MCP servers and skills apply. *Use it* at the start of a session, when the
  stack is unclear, or after switching projects.
- **`/new-feature`** - Explore, clarify, plan, and implement a multi-file change.
  Uses the project's verification mode; full review is not part of `fast`.
- **`/ship`** - Verify the existing final diff, run review where required, and
  report evidence or blockers. It does not restart implementation or commit.
- **`/build-ui`** - Build or redesign a page with Hallmark. Use a focused preview
  for feedback; the release verification sweep follows the project mode.
- **`/ui-audit`** - Audit existing UI for design, accessibility, and performance.
  Report findings without editing the UI.
- **`/i-have-adhd`** - Switch the session to answer-first, low-noise output
  (numbered steps, state restated, no preamble). Persists until "stop adhd mode".

> **Only `develop` is a primary agent**, so it is the only project agent the Tab
> switcher cycles to (alongside opencode's built-in `build`). `ui-designer`,
> `planner`, `reviewer`, and `explore` are **subagents** - they run when a command
> routes to them or when `develop` delegates, not via Tab. opencode's default
> agent is `build`, not `develop`; start with `@develop` or press Tab to switch.

### Quality gates

`.opencode/sops/QUALITY_GATE.md` is the definition of done: requirement
traceability, correctness, build/typecheck/lint/tests, design floor, visual
evidence, a11y and performance, review, and handoff. Gates are **risk-proportional**:
declare the change class (A-E) and keep applicable gates across all affected
surfaces. Required gates must pass or be **explicitly waived where allowed, with
a user-accepted reason**. A waived gate is never reported as passed.

`qa-gate` writes `.opencode/gate-status.json` for final checks. Use `--no-status`
for diagnostics (including `/ui-audit`) so they do not replace final evidence.
The pre-commit hook checks fresh UI and applicable backend evidence for staged
inputs. In mixed projects, run G4 against an explicit product UI directory so
script-only changes inside that scope can trigger the hook. The hook cannot
infer external render dependencies or all UI routes; G5 and CI still apply.
`copy-to-project.ps1` installs the hook and workflow; it does not
replace an existing active workflow. Review project CI settings in
[the workflow template](.opencode/ci/qa-gate.yml) before relying on G9:

- Web: set `QA_WEB_MODE` for mixed or ambiguous repos. Configure `QA_WEB_BUILD`,
  `QA_WEB_ARTIFACT`, `QA_WEB_PREVIEW`, and a loopback `QA_WEB_URL` to check a built
  SPA candidate. CI records the archive digest in `perf-status.json`. This
  checks one URL, not every route or G5 journey. For static HTML, use
  `QA_PERF_TARGET`; use `QA_UI_TARGET` when G4 scans different source files.
- Backend: CI runs every tracked `qa-api.config.json`. List additional required
  service roots in `QA_API_DIRS` (one per line). Use `QA_API_SETUP` for per-service
  frozen installs. For Python, create a separate environment per service and set
  `python` in its contract. Protected services need `hasAuth: true` and a 401 case.
- Mechanical checks: configure applicable `G2_*` commands. Dependency changes
  require a frozen install, tracked lockfiles, and an audit. For releases outside
  the single-root npm default, configure `SBOM_COMMAND` to write CycloneDX JSON
  to `$SBOM_OUTPUT`.

`qa-gate`'s render tier needs Chrome and `puppeteer-core`. Missing render
returns INCOMPLETE, not PASS. A clean `--static` result is a static result only;
it is not G4 render evidence. The hook rejects static evidence by default; its
explicit override does not satisfy the render gate or replace CI.

### Code structure check (G1)

`rtk node .opencode/scripts/code-health.mjs --files <changed source files>`
enforces the budgets in `CODE_QUALITY.md`. Exit `0` = no FAIL, `1` = a file
over 500 lines or a function over 80 (soft caps 300/40 warn), `2` = config
invalid or no source files found. Override budgets or ignore legacy paths only
in `.opencode/code-health.json` with a recorded reason; raising a budget to pass
is not a waiver.

---

## Verify the template

For template maintainers, run the regression suite and smoke test locally:

```powershell
npm test
```

```powershell
powershell -NoProfile -ExecutionPolicy Bypass -File ".\.opencode\scripts\check-template.ps1"
```

Expected: `failures: 0   warnings: 0` and `Template smoke test passed.`

```powershell
opencode plugin list
```

Expected: `graphify-auto-update` listed as `local` (a `-` in the ID column means the
plugin failed to load - check `opencode debug paths log`).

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
- **Graphify on demand.** Before the first graph build, adapt `.graphifyignore`
  and remove its `TEMPLATE STARTER` marker. Run
  `rtk node .opencode/scripts/preflight.mjs --build` to create a missing graph
  or `--update` to refresh it. Both commands refuse an unconfigured ignore
  file. If an old graph contains excluded files, move `graphify-out/` outside
  the project before rebuilding.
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
  missing entries - your rules are never removed or reordered.

---

## The rules that make it not-slop

1. **`docs/` first, detect second.** Read the documents, then detect the stack.
2. **One source of truth per fact.** No duplicated definitions across `docs/`,
   the SOP, and `AGENTS.md`.
3. **Use the browser where risk warrants it.** Test the affected flow; inspect
   rendered visuals where relevant. A screenshot does not replace a behavior test.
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
