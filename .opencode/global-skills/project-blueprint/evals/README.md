# Evals

This folder measures whether the skill still catches defects. It replaces prose
regression tests: a reworded-but-correct document must pass, and a seeded defect
must fail.

## Corpus

`corpus.json` holds three lists:

| List | Meaning | Scored by |
|---|---|---|
| `golden` | the shipped examples, which must stay clean | `run_evals.py golden` |
| `mechanical` | one injected defect per case, with the verifier marker that must fire | `run_evals.py mechanical` |
| `semantic` | one injected defect per case, with the rubric dimension and document a reviewer must report | `run_evals.py score` |

Each case patches a copy of `examples/full`; the original is never modified. A
patch must match exactly once, so a corpus that no longer fits the example fails
loudly instead of silently passing.

## Loop

```
python scripts/run_evals.py list
python scripts/run_evals.py golden
python scripts/run_evals.py mechanical

# one semantic case, end to end:
python scripts/run_evals.py stage --case S4-orphan-release-criterion --out .tmp/eval-S4
#   give .tmp/eval-S4 to an independent reviewer with references/review-rubric.md
#   save its JSON as .tmp/eval-S4/review.json
python scripts/run_evals.py score --case S4-orphan-release-criterion --report .tmp/eval-S4/review.json

# the whole corpus: one review JSON per case, plus a clean review of examples/full
python scripts/run_evals.py score --dir .tmp/reviews
```

`score --dir` expects `.tmp/reviews/<case-id>.json` for each semantic case and an
optional `golden.json` for the unmodified examples. Two numbers matter:

- **Mechanical recall** must be 100%. A miss means the verifier lost a check.
- **Semantic recall** must be at least 90% of the seeded cases.

`golden.json` measures false positives: a PASS verdict with no defects. Any defect
there is a rubric problem, not a document problem.

## Adding a case

1. Pick a defect class the skill has actually missed before, not a hypothetical.
2. Add the smallest text patch that creates exactly that defect.
3. Record `dim` and `docs` so the score can tell a lucky guess from a real finding.
   List every document a correct reviewer could reasonably name as the defect site.
4. Re-run `golden` and `mechanical`; the new case must not disturb them.

The corpus is the skill's quality memory. When a review finds a defect the corpus
does not cover, add the case before fixing the document.
