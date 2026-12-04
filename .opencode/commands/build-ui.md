---
description: "Build or redesign a page with the Hallmark anti-slop skill: pick a design direction, build the hero first, lint in a real browser, then expand. Use for new pages, landing pages, redesigns, and any UI that must not look AI-generated."
agent: ui-designer
subagent: false
---

Load `.opencode/skills/hallmark/SKILL.md`. Use its design flow, but this command
and the project SOP override the skill's release verification steps.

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
6. Apply the Phase 4 verify checkpoint in `DEVELOPMENT.md`. For `fast`, use
   Phase 5a, report `VERIFY: DEFERRED`, and stop before the sweep. Reuse the
   checkpoint decision; don't ask again.
7. Full verification only:

```bash
node .opencode/scripts/qa-gate.mjs <output>
```

Fix every FAIL. Fix or waive every REFLEX with real evidence in the CSS stamp.

## Verification beyond sloplint

For full verification, use Phase 6 and the class-specific G5/G6 checklist in
`QUALITY_GATE.md`. Otherwise report the actual status and say that UI has not
been visually verified.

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
