---
description: "Run full verification for the final diff, with class-specific evidence and review. Does not commit or push."
agent: develop
subagent: false
---

Use `.opencode/sops/DEVELOPMENT.md` and `.opencode/sops/QUALITY_GATE.md`. Reuse
existing work; do not start a new build/implementation cycle just to ship.
Ground any remaining implementation in the relevant project docs and stack.

## Verify checkpoint

`/ship` selects **full** verification for this run, regardless of the stored
`.opencode/verify-mode`. Do not change the stored preference or ask again for
browser or device verification. Do not commit, push or open a PR unless asked.

1. Reuse Phase 1 preflight evidence or run it if missing. Compute the final
   class with `rtk node .opencode/scripts/classify.mjs`. Run only applicable
   gates, retaining gates for all affected surfaces.
2. Run Phase 5b using the stack's verified commands. For affected server/schema,
   run `qa-api`; this does not replace missing evidence for other gates.
3. Run Phase 6. A/B skip browser; C/D run `qa-gate` plus G5 evidence for the
   configured viewport policy; D also runs G6. Native E uses device G6b.
4. Review per G7 and report per G8, including `VERIFY: <actual status>` and the
   actual CI status. Use `handoff.mjs` for format. If anything is blocked or
   incomplete, name the exact gate and next action; don't claim Done.
