# Changelog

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
