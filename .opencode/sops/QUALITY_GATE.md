# SOP — Quality Gate (Definition of Done)

Done = every applicable gate passed, or explicitly waived where permitted with
written user acceptance. This checklist is for **final verification**, not every
edit. Use [DEVELOPMENT.md](DEVELOPMENT.md) for scheduling and `fast` mode.

## Triage

Use the actual diff's `classify.mjs` result as the minimum. State the final
class; use the highest applicable class **and** keep gates from any other
affected surface (e.g. backend and web/native). Shared UI, tokens, layout
primitives and redesigns are D; do not downgrade for a small line count.

| Class | Trigger | Gates |
|---|---|---|
| A | Docs/comments/config/deps only | G0, G2 (scoped lint; audit on dep changes), G8, G9 |
| B | Logic, no user-visible UI change | G0–G3, G3b if server/schema, G7 as needed, G8, G9 |
| C | Existing web UI tweak | G0–G2, G3 if logic, G4, G5-fast, G7 as needed, G8, G9 |
| D | New/redesigned web screen or shared layout/UI | G0–G2, G3 if logic, G4, G5-full, G6, G7, G8, G9 |
| E | Native UI (React Native / Expo / Flutter) | G0–G3, G6b instead of web G4–G6, G7, G8, G9 |

G3b applies to every affected server/schema. G7 applies to multi-file code
changes or risk-sensitive changes (see G7), not clean class-A docs-only work.

## Gate 0 — Requirement traceability

- [ ] Quote the relevant requirement; say when sourced from the user instead of
  project docs. Report conflicts with PRD, stack, design or feature docs.
- [ ] Verify unfamiliar library APIs against the repo or official docs this session.

## Gate 1 — Correctness (B–E)

- [ ] Run the changed behavior. Cover network failures, empty results and invalid
  inputs where applicable. No unjustified type escapes, dead code, debug logs,
  TODOs, or hardcoded credentials.

## Gate 2 — Mechanical checks and dependencies

- [ ] Use detected stack's **Verify** commands (`rtk` prefix): build, typecheck,
  lint and tests where applicable; class A only scoped lint if supported.
- [ ] No new lint warnings vs pre-change baseline; if no baseline, report count
  and known pre-existing warnings. Don't fix unrelated lint debt.
- [ ] Missing required commands = report the gap (`N/A` only if truly inapplicable),
  not PASS. Ask for the command if necessary.
- [ ] Dependency change: pinned lockfile and relevant audit; high/critical
  findings block merge. Use frozen installs in CI.

## Gate 3 — Test coverage (logic)

- [ ] New logic has a behavioral test written with or before it; a bug fix has a
  regression test that fails before the fix. Never skip/delete tests to go green.
- [ ] If no runner exists, report that gap; don't silently add one.

## Gate 3b — Backend API + DB (server/schema changes)

- [ ] Every affected backend must have `qa-api.config.json`; create it if absent.
  Use [stacks/_backend.md](stacks/_backend.md) for config and verification details.
- [ ] `rtk node .opencode/scripts/qa-api.mjs --dir <backend-dir>` PASS (exit 0):
  tests, coverage floor (default 70%), real HTTP smoke (200/400/404, 401 with
  auth), no hardcoded secrets. Exit 3/missing runner or server is incomplete.
- [ ] Integration tests cover the HTTP contract, including 401 for protected
  routes. Define the contract before callers; verify migration on a fresh DB and
  provide rollback (down migration or documented safe rollback plan).
- [ ] Money/totals recomputed server-side; multi-row writes are transactional.
  Review auth before implementation and again at G7; retain guardrails.

## Gate 4 — Web design floor (C/D)

- [ ] `rtk node .opencode/scripts/qa-gate.mjs` PASS (exit 0, 0 FAIL) with render;
  for SPA assets use `<ui-dir> --url <preview-url>`. Static-only isn't render evidence.
- [ ] Follow [DESIGN_LAW.md](DESIGN_LAW.md): floor and ban list hold; fix REFLEX
  or record an allowed CSS-stamp exception with evidence.
- [ ] Fresh UI input hash and viewport policy in `gate-status.json`; stale G4
  and backend evidence are blocked by the installed hook. A waiver doesn't
  bypass machine-enforced checks. CI is the backstop, not visual proof.

## Gate 5 — Web visual evidence (C/D)

- [ ] Reuse the full-verification decision from Phase 4; don't ask again. Use
  `rtk node .opencode/scripts/qa-viewports.mjs` and Playwright CLI. C = `fast`;
  D = `full`. Default responsive widths: C 1280; D 320/768/1280/1440. Invalid
  policy blocks; for desktop-only cite `docs/qa-viewports.json`.
- [ ] Record viewport policy and screenshot paths. Check console, keyboard/tab
  reachability and visible focus; G4 covers overflow at the supported minimum.
- [ ] Where applicable: sticky/fold and hero content/CTA, reduced motion,
  empty/loading/error states, dark mode (or declared out of scope).

## Gate 6 — Web accessibility & performance (D)

- [ ] `rtk node .opencode/scripts/qa-perf.mjs --url <preview-url>` PASS (exit 0)
  on production preview: CLS < 0.1, LCP < 2.5 s, zero critical a11y issues,
  console errors, failed/4xx requests and minimum-width overflow. Attach numbers.
- [ ] Use Chrome DevTools for gaps in that check. Body text contrast >= 4.5:1,
  large text >= 3:1; images reserve space. Verify platform fallbacks where needed.
- [ ] Exit 3 (e.g. unavailable browser/axe) means unmeasured, not PASS.

## Gate 6b — Native UI (E)

- [ ] Attach phone/tablet screenshots from device/emulator. Verify 44pt/48dp
  touch targets without overlap, SafeArea, themes, contrast (G6 thresholds),
  async states and zero red app console errors. No device = not verified.

## Gate 7 — Review and evidence audit

- [ ] `reviewer` checks final class and evidence for multi-file code or risk to
  auth/session, input, network, file I/O or dependencies. For D/E keep the
  independent review; isolated logic fix with regression proof may self-review.
- [ ] Auth: capture reviewer guardrails before implementation (session binding,
  refresh rotation, lockout, permissions, MFA where relevant) and review again
  here. Address blockers; don't bundle unrelated refactors.
- [ ] Validate that visual/device evidence matches class and final diff; CI/hook
  cannot verify screenshots. Missing evidence is a blocker unless an allowed,
  named waiver was accepted. Never hide a gap by lowering the class.

## Gate 8 — Final handoff

Report in order: what works, how to see it, what's not done (and why), risks,
and one concrete next action. Give command/exit code or artifact paths.

- `CLASS: <A-E>` from the final diff classification, explain any escalation.
- `VERIFY: PASS | DEFERRED | LINT-ONLY | WAIVED` with a reason when not PASS.
  `PASS` means applicable local gates passed. `DEFERRED`/`LINT-ONLY` = **not Done**;
  complete Phases 5b/6 before finalizing. `WAIVED <gate and reason>` requires
  explicit written acceptance where allowed; never report it as PASS.
- `GRAPH:` and `VERIFY-MODE:` from preflight; `DELEGATION:` who ran or why not
  (required for B–E).

Run `rtk node .opencode/scripts/handoff.mjs <file>` for format, not evidence
truth. State CI status separately; if pending, don't claim Done.

## Gate 9 — CI and supply chain (all classes)

- [ ] CI backstop runs build/typecheck/lint/test on push/PR, `qa-api` per backend,
  `qa-perf` for web UI and G4 when applicable. Repo-wide checks don't change
  the class. If legacy failures exist, report baseline and get explicit acceptance
  for any applicable waiver; don't claim green CI.
- [ ] CI installs from frozen lockfiles and audits dependency changes; generate
  and attach release SBOM. Missing or pending CI is explicit in the handoff.

Never silently waive a gate. Record gate, accepted reason, actual evidence and
how to close the gap. A non-waivable floor or machine-enforced block still holds.
