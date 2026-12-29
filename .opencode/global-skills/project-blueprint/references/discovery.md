# Discovery Evidence

Owns the evidence behind the problem, the users, and the baseline: what was
observed, how, when, from whom, and how confident the team is. The PRD cites this
document; it does not invent the findings.

**Why it exists.** A PRD can be well structured and still be fiction. The skill's
"no invented content" rule catches a number with no source; it does not catch a
persona with no evidence or a problem statement that is only an opinion. This
document makes the difference visible.

**When to write one.** A new product, a new user segment, a contested problem, a
baseline nobody can measure, or a decision that spends real money. A small
internal tool with direct observation can cite that observation in the PRD and
skip this file.

**Boundaries (do not duplicate).**
- **PRD** owns the problem statement, personas, goals, and metrics. It cites the
  evidence here with a link or a one-line source.
- **DISCOVERY (here)** owns the raw findings and confidence. It does not restate
  the product decision or the final metric target.
- **DESIGN_BRIEF** owns visual direction. Discovery can report what users said
  about look and feel, but not the design decision.
- **ADR** owns a technical choice. Discovery can be cited as a constraint; it
  does not decide the architecture.

Write to `docs/DISCOVERY.md`.

---

---
status: draft
last-updated: <date>
owner: <name>
---

# <Project> - Discovery Evidence

## 1. Research questions

The questions this discovery answers, each tied to a decision.

| # | Question | Decision it informs | Owner |
|---|---|---|---|
| RQ1 | <question> | <PRD problem, persona, metric, or scope> | <name> |

## 2. Methods and sample

| Method | Who / what | When | Sample | Limitation |
|---|---|---|---|---|
| Interview | <role, not a real name> | <date> | <n> | <recall bias, small n> |
| Observation | <context> | <date> | <n sessions> | <observer effect> |
| Analytics | <event or table> | <date range> | <rows> | <instrumentation gap> |
| Desk research | <source> | <date> | <n sources> | <secondary data> |

- Recruitment and consent: <how participants were chosen and consented>.
- Privacy: <what is stored, anonymization, retention>. Never store names, contact
  details, or verbatim quotes that identify a person.

## 3. Findings

Separate observation from inference. A finding names its evidence; an inference
names the finding it rests on.

| # | Finding (observation) | Evidence | Confidence | Implication |
|---|---|---|---|---|
| F1 | <what was observed> | <interview 3, analytics, source link> | high / med / low | <what it means for the product> |
| F2 | <...> | <...> | <...> | <...> |

- Counter-evidence: <a finding that weakens the main hypothesis, or "none found">.
- What we could not learn: <gap, and how it will be tested later>.

## 4. Persona evidence

Each persona in the PRD cites at least one finding. A persona with no evidence is
a hypothesis, not a persona.

| Persona | Evidence | Confidence | Notes |
|---|---|---|---|
| <persona> | F1, F2 | <...> | <...> |

## 5. Baseline evidence

Every baseline in the PRD metric table names where the number came from. "We
think" is not a baseline.

| Metric | Baseline | Source | Period | Confidence |
|---|---|---|---|---|
| <metric> | <number or none (new)> | <log, survey, interview> | <date range> | <...> |

## 6. Decisions and next questions

| # | Decision | Evidence | Date | Owner |
|---|---|---|---|---|
| D1 | <continue / narrow scope / stop / test again> | F1, F2 | <date> | <name> |

- Next research: <question, method, date>.
- Open questions: <link to PRD Sec. 11>.

## 7. Links

- [PRD.md](PRD.md) - [TRD.md](TRD.md)
- [DESIGN_BRIEF.md](DESIGN_BRIEF.md) - [GLOSSARY.md](GLOSSARY.md)
