# Blueprint Review Rubric (semantic gate)

The mechanical script proves the documents are well formed. This rubric proves they
are coherent. Both gates are required; neither substitutes for the other.

## Who runs it

An independent reviewer: a subagent or a second model that did not write the
documents. Give it only the document paths and this rubric. Do not give it the
author's summary, self-assessment, or expected result - an echo is not a review.

The reviewer is read-only. It must not edit, create, move, or rewrite a file. Its
entire output is the report below.

Without an independent reviewer the gate is `UNVERIFIED`. Reading your own work
back is not a review, and self-approval is never a PASS.

## Scoring

Seven dimensions, each scored `2`, `1`, or `0`.

| Score | Meaning |
|---|---|
| 2 | Checked and clean. Evidence names the place that proves it. |
| 1 | Partly checkable or partly covered; name exactly what is unproven. |
| 0 | A defect exists. Name the document, the line, and the contradicting fact. |

A dimension that genuinely does not apply (no data model, no rendered UI) is `N/A`
with one reason. `N/A` is never a way to skip a document that was requested.

| Dimension | Question | Detailed checks |
|---|---|---|
| R1 Traceability | Does every US, FR, and REQ resolve to exactly one definition, does every Must story reach a task, and does every FR name a verification method? | `verification.md` Sec. 3 |
| R2 Single source of truth | Is each shared fact and each shared term stated once, with the other documents linking instead of restating a different value or a synonym? Is an accepted ADR contradicted by the design? | Sec. 4, Sec. 11 |
| R3 Data-model coverage | Can the schema store every field a story or flow step enters or shows? | Sec. 5 |
| R4 No invented content | Does every number, persona, claim, endpoint, and metric trace upstream or sit as a dated `TBD` with a validation plan? | Sec. 6, Sec. 11 |
| R5 Open questions | Is every BLOCKING question answered, every `Q#` defined, every answer written into its owning document, and did the close-questions offer happen once? | Sec. 7, Sec. 9 |
| R6 Lifecycle and phasing | Do Definition of Done, gates, phases, dependencies, the test strategy, the guardrails, and the accepted ADRs agree with each other and with the feature `depends-on` graph, and does every exit-gate requirement have a home in the PRD (milestone, DoD, or NFR) with nothing the PRD schedules for a later phase? | Sec. 8, Sec. 11 |
| R7 UI contract and evidence | Does each `ui: true` feature have a contract whose states, viewports, acceptance criteria, and evidence match the flow and the tasks, with an evidence row for every acceptance criterion and an artifact named in every row? | Sec. 10, `ui-verification.md` |

## Verdict

| Condition | Verdict |
|---|---|
| Any dimension `0` | `FAIL` |
| Any dimension `1`, or no independent reviewer | `UNVERIFIED` |
| All applicable dimensions `2`, with justified `N/A` | `PASS` |

`FAIL` blocks "done". `UNVERIFIED` is reported as its own status, never softened to
PASS, and the reason is the missing reviewer or the unproven dimension.

## Defect statement

One line per defect, in this shape:

`<Dim> <Doc> <Section or line>: <statement> - contradicted by <Doc> <place>.`

- Blocker: breaks structure, traceability, or a promised capability.
- Major: two documents disagree, or a required coverage is missing.
- Minor: only when it changes what a reader would build.

Style, wording, and formatting preferences are not defects. If a finding does not
change meaning or break a declared rule, drop it. A reviewer that reports taste
instead of contradictions is failing this rubric.

## Report format

```markdown
| Dim | Score | Evidence or defect |
|---|---|---|
| R1 Traceability | 2 | each story maps to one requirement and one task |
| R2 Single source of truth | 0 | PRD Sec. 6 defers export; TRD Sec. 8 ships POST /export in P1 |
| R3 Data-model coverage | N/A | no data model in scope |
| R4 No invented content | 2 | every measured baseline traces to Sec. 3 |
| R5 Open questions | 2 | both open questions are owned, dated, and not blocking |
| R6 Lifecycle and phasing | 2 | gates cover every Must story; depends-on is acyclic |
| R7 UI contract and evidence | 1 | the empty state is named in the flow but absent from the contract states |

VERDICT: FAIL
```

Then, for eval scoring, the same result as one JSON object:

```json
{
  "verdict": "FAIL",
  "scores": {"R1": 2, "R2": 0, "R3": null, "R4": 2, "R5": 2, "R6": 2, "R7": 1},
  "defects": [
    {"dim": "R2", "doc": "IMPLEMENTATION_PLAN.md", "statement": "P1 includes day totals while PRD Sec. 10 defers them to P2"}
  ]
}
```

`null` means `N/A`. `scripts/run_evals.py score` reads this JSON.

## Reviewer prompt

Paste this with the document paths:

```
You are the independent reviewer for a blueprint under docs/. You did not write it.
Read every document listed, then score these seven dimensions using the rubric:
R1 traceability, R2 single source of truth (including glossary terms and accepted
ADRs), R3 data-model coverage, R4 no invented content (including evidence for
problem, persona, and baseline), R5 open questions, R6 lifecycle and phasing
(including the test strategy, guardrails, and ADR links), R7 UI contract and
evidence.
Score 2, 1, 0, or N/A with a reason. Report only defects that change meaning or
break a rule, each as: dimension, document, line, statement, contradicted by.
Do not edit or create files. End with VERDICT: PASS, FAIL, or UNVERIFIED, and one
JSON object in the rubric's format.
```
