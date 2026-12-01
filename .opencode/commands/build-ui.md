---
description: "Build or redesign a page with the Hallmark anti-slop skill: pick a design direction, build the hero first, lint in a real browser, then expand. Use for new pages, landing pages, redesigns, and any UI that must not look AI-generated."
agent: ui-designer
subagent: false
---

Load `.opencode/skills/hallmark/SKILL.md` and follow its Flow. This command pins the
project-specific parts of that flow.

## Arguments

- `<prompt>` — build something new.
- `redesign <path>` — full redesign keeping content and wiring.
- `audit <path>` — report only (`/ui-audit` is the richer version).

Hallmark never touches an existing design unless the user names it. If the user
asked for a new feature in an existing app, use the app's own system instead and
say so.

## Flow pinning

0. Pre-flight: detect the stack (`.opencode/sops/STACKS.md` phase 0b) and load one
   `.opencode/sops/stacks/*.md`. Note any locked `docs/DESIGN.md` (the `design-md` system) or a root `DESIGN.md` — it
   overrides Hallmark themes.
1. Ask once: material, audience, use, tone. Never invent material.
2. Shape the page, then name it.
3. Deal a theme (`node .opencode/skills/hallmark/scripts/theme.mjs deal`), or design
   freely when the user asks for custom.
4. Load only: the chosen theme file, `references/gates.md` 1-4, plus
   layout / imagery / craft / genre as needed.
5. Build the hero alone. Render it during implementation for feedback. Then build
   the rest of the page. This tracer render is not Phase 6 evidence.
6. Before the full sweep, apply the Phase 4 verify checkpoint from
   `DEVELOPMENT.md` (`.opencode/verify-mode`: `auto` | `ask` | `off`). For `ask`,
   prompt once for full / defer / lint-only. Only full verify proceeds to the
   sweep below. This is the only verification question; the sweep does not ask again.
7. Sweep:

```bash
node .opencode/scripts/qa-gate.mjs <output>
```

Fix every FAIL. Fix or waive every REFLEX with real evidence in the CSS stamp.

## Verification beyond sloplint

The Phase 4 verify checkpoint (`DEVELOPMENT.md`) already asked; do not ask again.
If the user chose "full verify", run the browser pass; if they deferred or waived
it, record `VERIFY: DEFERRED` / `VERIFY: WAIVED <reason>` and state "UI not visually
verified".

- Screenshots per class (C: 1280 only; D: 320 / 768 / 1280 / 1440) via the `playwright-cli` CLI.
- `chrome-devtools` MCP against the production/preview server: console, network,
  a11y critical, LCP, CLS.
- Keyboard pass: Tab reaches every control, focus visible.
- Reduced motion: animations degrade to instant.
- Empty / loading / error states exist.
- Dark mode implemented or declared out of scope.

## Output

```
Direction: <one sentence>
Files: <paths>
qa-gate: <PASS/FAIL, exit code, counts>
Screenshots: <paths>
Waivers: <gate + evidence + reason, or none>
Not done: <what and why>
Next: <one action>
```

Never describe the design in adjectives. Show the evidence.
