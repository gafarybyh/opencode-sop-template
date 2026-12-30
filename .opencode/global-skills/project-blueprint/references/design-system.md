# Design Contract Document

Owns the executable visual rules for UI implementation. Write to
`docs/DESIGN.md` at the docs root, never `docs/design/DESIGN.md`.

This document translates the approved design direction into constraints an
implementation agent can follow. It does not replace the design brief, token
files, component source, Storybook, or App Flow.

**Boundaries (do not duplicate).**
- **DESIGN_BRIEF** = design intent, references, and approval (when that document
  is requested; otherwise the brief's facts live in `DESIGN.md` Sec. 0-1).
- **DESIGN.md (here)** = visual rules and exception control.
- **Actual token files** = authoritative color, type, spacing, and shape values.
- **Component source / Storybook** = authoritative component API and behavior.
- **APP_FLOW** = user behavior, decisions, and screen-state definitions (or the PRD
  `Flow and states` section when APP_FLOW is not requested).
- **UI contract** = feature visual application, canonical viewport render matrix,
  and references to App Flow states; it does not redefine behavior or states.
- **TRD** = architecture, technical NFRs, and platform constraints.

For web UI, read the `modern-web-guidance` skill at the start of implementation
or UI updates. Search and retrieve current guides for each applicable capability,
then record the guide IDs, fallbacks, and exceptions in Sec. 6. Repeat the
capability-specific search at implementation time because guidance evolves.

Write to `docs/DESIGN.md`.

---

# <Project> - Design Contract

## 0. Header
| Field | Value |
|---|---|
| Project | <name> |
| Owner | <name> |
| Approver | <name> |
| Status | draft / in review / approved |
| Last updated | <date> - Version <v0.1> |
| Related | [DESIGN_BRIEF.md](DESIGN_BRIEF.md) - [TRD.md](TRD.md) |

## 1. Art direction and design principles
Direction: <one sentence: the visual idea this product commits to>.
Register: restrained (utility surfaces) / directed (expressive surfaces).
Success signal: <what a reviewer looks at to judge that direction was met>.

<Decide the identity before any layout rule. Each row is a decision with a
rationale, never an adjective: a style word with no row implementing it is a
defect, and the verifier rejects untranslated wording in this section. When a
DESIGN_BRIEF exists, reference it instead of restating its rationale.>
| Decision | Chosen direction | Rationale |
|---|---|---|
| Composition | <density, grid, alignment, rhythm> | <why it serves the task> |
| Typography voice | <family class, weight contrast, case, scale ratio> | <...> |
| Colour direction | <palette logic, single accent role, default light or dark> | <...> |
| Shape, surface, elevation | <radius, border, shadow stance> | <...> |
| Iconography, illustration | <system and stroke, or none> | <...> |
| Distinctive element | <the one thing only this product has> | <...> |

<3-5 principles. Every principle needs an observable rule, not only an adjective.>
| Principle | Observable rule | Counterexample |
|---|---|---|
| <calm> | <one primary accent; restrained decoration> | <competing accents on every card> |

## 2. Authoritative sources
| Artifact | Authoritative path or link | Owner |
|---|---|---|
| Tokens | <actual CSS/JSON/token package> | <name> |
| Components | <source, Storybook, or component package> | <name> |
| Page patterns | <existing approved patterns> | <name> |
| Brand assets | <approved asset source> | <name> |
| Browser support | <project policy> | <name> |
| Terms and labels | [GLOSSARY.md](GLOSSARY.md) | <name> |

If an authoritative source does not exist, mark it `TBD` and create an explicit
decision or implementation task. Do not invent token values or component APIs.

## 3. Visual rules

> Scope note: The strict defaults below (one accent capped at three uses, no
> gradients/glow/glass, no text over images, no nested cards, no condensed
> display faces) target utility, operational, and data-heavy product UI. For
> marketing, editorial, or brand-led pages, override them in Sec. 8 with a
> brief-grounded rationale rather than applying utility rules blindly.

### Typography
- Font sources and roles: <links to authoritative tokens>.
- At most five roles (display, heading, body, label, mono) and at most two weights.
- Body text is 16px or larger, line-height 1.4-1.6, measure 45-75 characters.
- One scale ratio between 1.15 and 1.33; a size outside the scale needs Sec. 8.
- Numbers in tables, metrics, and money use tabular figures; no letter-spacing on
  numbers, because a changing value must not shift its column.
- No all-caps body text, no condensed display face in product UI, no justified text,
  no fake small caps, no text baked into an image.
- Display, heading, body, label, and mono usage: <rules>.
- Fluid type and zoom behavior: <approved rule>.

### Color
- Semantic color roles: <links to authoritative tokens>.
- Text, component boundary, and focus contrast targets: <approved targets>.
- One accent, at most three uses per screen; a second accent needs Sec. 8.
- Contrast is stated as numbers: text 4.5:1, boundaries and focus 3:1.
- No gradient, glow, blur, or glass surface except where the data itself is encoded.
- Body text is not pure #000 on pure #fff, and muted text still clears 4.5:1.
- Never use color alone for success, error, status, or other essential state.
- Forced-colors and dark-mode behavior when in scope: <rule or N/A reason>.

### Spacing, shape, and elevation
- Spacing scale: <link>.
- Base unit 4px or 8px; every gap is a multiple of it or a named token. No 13px,
  18px, or 22px invented at the call site.
- Radius and border rules: <link>, one radius scale and one border color.
- Shadow/elevation rules: <link>, either no shadow or one named level. No glow.
- Numbers right aligned, prose left aligned, headings aligned to the text column.
- No card inside a card, no centred paragraph longer than one line, no text over
  an image.
- New values require the exception process in Sec. 8.

### Layout and responsive behavior
- Page layout versus component-container behavior: <rules>.
- Use container-driven adaptation when component context matters more than viewport size.
- Use dynamic viewport units where mobile browser chrome affects layout.
- Reserve media space with aspect ratio or dimensions to prevent layout shift.
- Fix overflow at its source; do not mask it with `overflow: hidden`.
- Preserve DOM/focus order when visually ordering interactive content.

### Motion
- Duration/easing sources: <links or N/A reason>.
- 120-200ms for a state change, 400ms maximum for a panel; ease-out on enter,
  ease-in on exit. No bounce, spring, or overshoot on data.
- No parallax, no scroll-jacking, no autoplay, no idle animation, no decorative
  marquee, and no animation that delays content the user came to read.
- Loading is a skeleton that mirrors the final layout or a text status; never a
  centred spinner replacing the content.
- Reduced-motion behavior: <rule>. Reduced motion removes movement, never information.
- Essential information must not depend on animation alone.

### Imagery and assets
- Asset sources: <approved source, or none>.
- Use CSS, SVG, or a chart instead of a raster image when it carries the same
  information with less weight.
- Every image declares width and height or an aspect ratio and sizes to its
  container.
- No image is added to fill empty space, and no stock photo or illustration that
  does not carry product information; never invent a logo or brand asset.
- Formats and weight budget: <project rule, e.g. AVIF or WebP with a fallback>.
- Third-party assets record source, license, and attribution in Sec. 2 Brand
  assets or beside the asset; licensed assets need an owner.

### Media, 3D, and canvas
- Three.js, WebGL, and canvas are allowed only when the feature answers a question a
  2D view cannot; state that question in one sentence as `canvas-question`.
- Do not encode a single-variable comparison in 3D: a 3D bar or pie of one series adds
  depth without information. 2D remains the default for one metric over time.
- No decorative 3D, no idle rotation, no autoplay camera, no particle or parallax
  background. Motion starts on user action only.
- The values must exist without the canvas: a table, list, or text mirror carries the
  same numbers and stays reachable by keyboard.
- Fallback is mandatory: without WebGL, or on a device that reports low power, render
  the 2D fallback named in `canvas-fallback`.
- Budget before build: pinned library version and size, draw calls, and first
  interactive. A frame drop loses to a readable number.
- Reduced motion renders one static angle; orbit and selection stay available.

### Anti-slop defaults
These are banned unless the product itself requires them and Sec. 8 records why.

- Hero metrics that repeat the cards below, and three equal feature cards as a
  default page shape.
- Emoji as interface icons, stock illustrations, fake dashboards or screenshots
  inside the product, and lorem text left in a handoff.
- Gradient or blurred-blob heroes, glass cards, neumorphic controls, and
  glow-on-hover as the only affordance.
- Precision the data does not have: four decimals, `0.00` for an unknown value, a
  percentage with a fake second digit.
- Duplicate numbers on one screen, a chart without a stated question, and a chart
  axis trimmed to exaggerate a difference.
- Icon-only buttons without an accessible name, dead controls, and links styled as
  plain body text.

Each ban removed by an approved exception must state what replaces it, not only
that the ban is waived.

## 4. Component selection
| Need | Approved component or pattern | Use when | Source |
|---|---|---|---|
| <primary action> | <component> | <condition> | <link> |

Reuse an approved component or composition before proposing a new one. A new
component needs a documented gap, owner, states, and reuse boundary.

## 5. Interaction and accessibility
- Semantic native HTML before custom ARIA: <project rule>.
- Keyboard path, logical focus order, and visible `:focus-visible`: <rule>.
- Labels, instructions, accessible names, and error associations: <rule>.
- Live-region use for dynamic updates: <rule>.
- Target size, reflow, zoom, and text scaling: <rule>.
- Forms: persistent labels, appropriate autocomplete, native constraints where suitable,
  validation on blur/submit, error clearing on input, and focus to the first invalid
  field or error summary after failed submission.
- Manual keyboard and screen-reader checks when applicable: <owner and scope>.
- Automated checks supplement, but never replace, manual usability review.

## 6. Modern web guidance
| Capability | Guide ID | Retrieved | Applied rule or fallback | Exception / owner |
|---|---|---|---|---|
| <responsive layout> | <current guide id> | <date> | <rule> | <exception or -> |

- Browser support policy: <link>.
- Record the specific rule or fallback applied, not only the guide title.
- Repeat the search for the actual capability at implementation start.
- If `modern-web-guidance` is unavailable, record the limitation and name the
  project standard used instead.

## 7. Project-specific anti-patterns
<These are review triggers grounded in this product, not universal aesthetic bans.>
| Pattern | Why it conflicts with this product | Approved exception |
|---|---|---|
| <pattern> | <reason> | <exception or none> |

## 8. Exception process
- Propose: <who can propose a token/component/visual exception>.
- Approve: <named approver>.
- Record: <where the decision and rationale are stored>.
- An implementation agent must not approve its own exception.

## 9. Verification handoff
- Verification rules live in the skill reference `references/ui-verification.md`;
  generated feature/task docs link their applicable acceptance and evidence rows.
- Each new UI feature links a contract under `design/patterns/`; small changes
  link their existing approved pattern.
- Blueprint phase defines required evidence; implementation phase supplies it.
- Required evidence includes declared viewports, states, commands, screenshots,
  automated checks, manual checks, and remaining deviations.

## 10. Open questions
| # | Question | Owner | Needed by |
|---|---|---|---|
| Q1 | <...> | <name> | <date> |

## 11. Links
- Direction: [DESIGN_BRIEF.md](DESIGN_BRIEF.md) - Flow: [APP_FLOW.md](APP_FLOW.md)
- Technical constraints: [TRD.md](TRD.md) - Plan: [IMPLEMENTATION_PLAN.md](IMPLEMENTATION_PLAN.md)
- Terms: [GLOSSARY.md](GLOSSARY.md) - Evidence: [DISCOVERY.md](DISCOVERY.md)
