# Glossary Document

Owns the canonical vocabulary: one spelling per term, what it means in this
product, the aliases that are forbidden, and which document owns the underlying
fact. It does not own status values, prices, endpoints, or other facts - it links
to their owner.

**Why it exists.** Two documents can agree on a value and still disagree on the
word for it (`pickup slot` vs `time slot` vs `slot`). That drift defeats the
skill's one-source-of-truth rule just as surely as two different totals. The
glossary is the one place that decides the word.

**Boundaries (do not duplicate).**
- **PRD / TRD / BACKEND_SCHEMA** own the meaning and values of their facts. The
  glossary gives the term one sentence and links to the owner; it never restates
  a status enum, a money format, or an endpoint.
- **APP_FLOW** owns screen and state names. The glossary records the term and
  points to the flow; it does not redefine a state.
- **DESIGN.md / UI contract** own visual treatment. The glossary may name a UI
  concept, but not its styling.
- **ADR** owns a decision. The glossary may name the decision, but links to it.

Use it when two or more documents share a domain term, when a synonym is likely
(`order` vs `booking`, `customer` vs `client`), or when a term is specific to the
product and a new reader would guess wrong. A one-document project with no
ambiguous terms does not need it.

Write to `docs/GLOSSARY.md`.

---

---
status: draft
last-updated: <date>
owner: <name>
---

# <Project> - Glossary

## 1. Terms

One row per canonical term. Sort alphabetically. A term appears once; synonyms
point to it in the Aliases column and are never used in another document.

| Term | Definition (one sentence) | Aliases (do not use) | Owner | Source of truth |
|---|---|---|---|---|
| Order | A customer's request for a quantity of one item on a market day. | booking, preorder | Product lead | [PRD.md](PRD.md) Sec. 6 |
| Market day | The selling date that groups one day's orders. | selling day, event | Product lead | [PRD.md](PRD.md) Sec. 6 |
| Pickup slot | The 24-hour HH:MM time at which a customer collects an order. | time slot, pickup time | Product lead | [BACKEND_SCHEMA.md](BACKEND_SCHEMA.md) Sec. 5 |
| Unpaid total | The sum of amounts for orders whose status is unpaid on one market day. | balance, outstanding | Product lead | [PRD.md](PRD.md) Sec. 6 |

## 2. Deprecated terms

Keep a retired term here for one release so old links and readers can find the
replacement. Do not delete the row silently.

| Retired term | Replaced by | Date | Reason |
|---|---|---|---|
| <term> | <canonical term> | <date> | <rename, merged concept, wrong domain word> |

## 3. Naming rules

- Product term: <singular, lowercase, the exact spelling used in prose>.
- Code identifiers: <snake_case in the schema, camelCase in the API - and where>.
- UI copy: <sentence case or title case, and the approved label for the term>.
- Language: <the term is kept in English, or translated; one language per term>.

## 4. Open questions

| # | Question | Owner | Needed by |
|---|---|---|---|
| Q1 | <term with two plausible meanings> | <name> | <date> |

## 5. Links

- [PRD.md](PRD.md) - [TRD.md](TRD.md) - [BACKEND_SCHEMA.md](BACKEND_SCHEMA.md)
- [APP_FLOW.md](APP_FLOW.md) - [DESIGN.md](DESIGN.md)
- Decisions: `decisions/` when the term is defined by an architecture choice.
