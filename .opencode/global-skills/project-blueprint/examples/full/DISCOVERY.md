# Kedai Roti Pre-order - Discovery Evidence

---
status: draft
last-updated: 2026-03-12
owner: Product lead
---

## 1. Research questions

| # | Question | Decision it informs | Owner |
|---|---|---|---|
| RQ1 | How does a home baker track paid and unpaid orders today? | PRD problem and persona | Product lead |
| RQ2 | How often is an order marked twice or handed over unpaid? | PRD baseline and metrics | Product lead |
| RQ3 | Can the list be run one-handed at a stall? | PRD constraint and UI scope | Design lead |

## 2. Methods and sample

| Method | Who / what | When | Sample | Limitation |
|---|---|---|---|---|
| Interview | Home bakers at two weekend markets | 2026-03-07 to 2026-03-08 | 6 bakers | recall bias; small n |
| Observation | One stall for one market morning | 2026-03-08 | 1 session, 41 orders | observer effect |
| Paper log review | The baker's current order log | 2026-03-08 | 2 market days | handwriting and missing rows |

- Recruitment and consent: bakers were approached at their stall and agreed to a
  15-minute conversation; no payment was offered.
- Privacy: participant names and contact details are not stored; findings use a
  role label only.

## 3. Findings

| # | Finding (observation) | Evidence | Confidence | Implication |
|---|---|---|---|---|
| F1 | All 6 bakers keep orders in a chat thread, not a list. | interview 1-6 | high | the product replaces a thread with one list |
| F2 | 4 of 6 described a double-marked or handed-over unpaid order in the last month. | interview 2, 3, 5, 6 | med | paid state must be visible on the row |
| F3 | The list is read one-handed while the other hand holds a bag. | observation, interview 4 | high | primary actions stay in the lower half at 360px |
| F4 | The paper log missed 3 of 41 observed orders. | paper log review | med | a digital list can close the gap, not prove it |

- Counter-evidence: one baker (interview 4) said the chat thread already works and
  would not switch without a faster add flow.
- What we could not learn: whether the 4 missed pickups per day baseline holds in a
  busy month; the two-week tally will test it.

## 4. Persona evidence

| Persona | Evidence | Confidence | Notes |
|---|---|---|---|
| Home baker | F1, F2, F3 | high | 6 interviews plus one observation |

## 5. Baseline evidence

| Metric | Baseline | Source | Period | Confidence |
|---|---|---|---|---|
| Missed pickups per market day | 4 | paper log and interviews | 2026-02 to 2026-03 | med |
| Orders marked paid twice per day | 5 | paper log and interviews | 2026-02 to 2026-03 | med |

## 6. Decisions and next questions

| # | Decision | Evidence | Date | Owner |
|---|---|---|---|---|
| D1 | Build the order list first; defer accounts and payments. | F1, F2 | 2026-03-12 | Product lead |
| D2 | Keep the add flow to five fields; no menu entity in P1. | F4 | 2026-03-12 | Product lead |

- Next research: run the two-week paper tally during P1 to confirm the baseline.
- Open questions: see [PRD.md](PRD.md) Sec. 11.

## 7. Links

- [PRD.md](PRD.md) - [TRD.md](TRD.md)
- [GLOSSARY.md](GLOSSARY.md) - [DESIGN_BRIEF.md](DESIGN_BRIEF.md)
