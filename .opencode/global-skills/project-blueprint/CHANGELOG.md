# Changelog

## 1.8.0

Adds an explicit art direction stage so a UI gets a chosen visual identity instead
of the template's default look, plus asset rules and an identity review.

- `references/design-system.md`: Sec. 1 becomes "Art direction and design
  principles" with a register (restrained or directed) and a decision table
  (composition, type voice, colour, shape and surface, iconography, distinctive
  element) where each row needs a rationale. Adds an "Imagery and assets"
  subsection: no filler images, source/license tracking, formats, no invented
  brand assets, CSS/SVG before raster.
- `references/design-brief.md`: Sec. 8 becomes "Art direction" with the same
  decision table, mood tied to those rows, references that name what to take and
  what not to copy, and proportionality for reference research.
- `references/ui-verification.md`: design-ready gate checks the recorded art
  direction, references and asset plan; the independent review adds Art
  direction, Identity and Intent rows; the slop checklist adds two identity
  questions; the evidence report adds an art direction conformance row.
- `SKILL.md`: art direction before layout in the UI scope routing and workflow,
  a rule requiring identity before decoration, and no universal aesthetic.
- Verifier: accepts the renamed Sec. 1 heading (`## 1. Design principles` stays
  valid for existing docs) and scans the art direction rows for untranslatable
  wording. Tests and the full example are updated.

## 1.7.0

Closes the six material gaps found by auditing the skill against ISO/IEC/IEEE 29148,
arc42, ADR practice, Google design docs, GitHub Spec Kit, and AWS Kiro.

- Add `references/glossary.md` (`docs/GLOSSARY.md`): one canonical spelling per
  shared term, an owner, and a source-of-truth link; a synonym is a defect.
- Add `references/adr.md` (`docs/decisions/ADR-NNN-<slug>.md`): Nygard structure
  plus rejected alternatives and status history; accepted ADRs are immutable and
  superseded by a new record.
- Add `references/discovery.md` (`docs/DISCOVERY.md`): research questions, methods,
  findings, and evidence for every persona and baseline claim.
- PRD: an `Evidence` line under the problem, a `Guardrail` column on every metric,
  persona evidence, and a Definition of Done that names instrumentation and
  monitoring.
- TRD: a `Verify by` column on every FR, a numbered verification and test strategy
  (unit, integration, E2E, accessibility, performance, security, migration), cost,
  localization/time/accessibility, and a complete API contract (error model,
  versioning, idempotency, pagination). Sections now run to 16.
- Compact PRD: `Evidence` and `Guardrail` lines plus at least one measurable
  constraint.
- Verification: requirement lint (one actor, one behavior, no vague qualifier) and
  an optional EARS pattern for conditional behavior.
- Optional artifacts have declared fallback owners; no fact is left ownerless when
  DISCOVERY, GLOSSARY, or an ADR is out of scope.
- Verifier: new checks for PRD guardrails and evidence, TRD Verify by, test strategy,
  API contract fields, glossary structure, ADR structure, discovery confidence, and
  optional-artifact links; all are warning-free on both examples.
- Tests and evals: the unit suite passes; corpus grows to 13 mechanical and 13 semantic
  cases, one per gap plus regression coverage.

## 1.6.2
- Eval harness tightened: `evals/corpus.json` now carries `expect_any` keywords
  on all 7 semantic cases, and `scripts/run_evals.py` requires at least one
  keyword match in the defect statement so credit is no longer granted on
  dimension + document alone.
- `references/design-system.md` Sec. 3 clarifies that strict visual defaults
  (accent cap, no gradients/glass, no text over images, no nested cards) apply
  to utility/product UI; marketing, editorial, and brand-led pages override
  them via Sec. 8.
- `modern-web-guidance` requirement stays intentional so agents pull current
  web design standards during blueprint and implementation.

## 1.6.1
- `examples/full` made coherent after six independent blind review rounds: the
  assistive-technology pass owner now matches DESIGN.md; 360px and 320px are declared
  and evidenced; the duplicate-order path has an acceptance criterion and an artifact;
  the add-order postcondition is unpaid; the P1 quality gate, offline tolerance, and
  go-live date agree across PRD, TRD, and the plan; duplicated open questions and
  unsourced baselines are gone.
- Rubric R6 checks that every exit-gate requirement has a PRD home and nothing in a
  gate is scheduled by the PRD for a later phase. R7 requires an evidence row for
  every acceptance criterion and a named artifact in every row.
- The rubric's scoring example no longer mirrors any eval case.
- Corpus: S1 seed sharpened so totals move to P2; M5 retargeted after the TRD
  open-question dedupe.
- Measured with independent blind reviewers: mechanical 6/6, semantic 7/7, golden
  review clean, 49 tests pass.

## 1.6.0

- Add document tiers: one spec by default, a build tier and a UI tier only when the
  scope needs them; App Flow and Design Brief become optional with a declared
  fallback owner for their facts.
- Add `references/review-rubric.md`: seven scored dimensions, a verdict rule, and a
  fixed report format for the semantic gate.
- Self-review no longer counts as verification; without an independent reviewer the
  semantic gate reports `UNVERIFIED`.
- One language policy: prose in the user's language, ASCII for code, IDs, frontmatter
  values, file names, and diagram labels; typographic punctuation still rejected.
- Question batching capped at 4 to match common picker limits.
- Add the defect-corpus eval harness (`scripts/run_evals.py`, `evals/`).

## 1.5.0

- Repair the full example so it passes its own semantic checks: one owning task per
  scope item, a backend task, consistent phasing, single-baker scalability, closed
  acceptance-to-evidence mapping.
- Add semantic regression tests over `examples/full`.

## 1.4.0

- Baseline: six-document blueprint, UI design contracts, mechanical verifier.
