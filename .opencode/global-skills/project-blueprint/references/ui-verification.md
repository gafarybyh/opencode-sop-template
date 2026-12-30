# UI Verification

Use this reference for UI scope in blueprint and implementation handoff. It has
two different gates: design-ready before coding and UI done after implementation.
A blueprint must not claim implementation evidence that does not exist yet.

## 1. Design-ready gate

Before implementation starts:

- [ ] UI scope and the applicable mode are explicit.
- [ ] `docs/DESIGN.md` exists at the docs root for generated UI contracts.
- [ ] The design direction and exception approver are named.
- [ ] Art direction is recorded: a register, a visual concept, and at least six
      decisions (composition, type voice, colour, shape and surface, iconography,
      distinctive element), each with a rationale and no untranslated adjective.
- [ ] Reference research, when done, names what to take and what not to copy, or
      the doc records that an approved existing system made it unnecessary.
- [ ] Assets in scope name their source, license, and format; or the doc records
      that no asset is needed.
- [ ] Authoritative token and component sources are linked or have explicit tasks.
- [ ] Each new UI feature has a contract under `docs/design/patterns/`; small
      changes link their existing approved pattern.
- [ ] User decision, content priority, layout, components, states, content,
  accessibility, acceptance criteria, and required evidence are specified.
- [ ] Required viewports and states are concrete, not `TBD`.
- [ ] References say what to take and what not to copy.
- [ ] A canvas or 3D feature declares `canvas-question`, `canvas-fallback`, and
      `motion-policy`, and names the accessible mirror.
- [ ] Typography declares concrete size/weight roles and tabular figures, or N/A.
- [ ] Color states one accent budget and numeric contrast targets, or N/A.
- [ ] Spacing declares a base unit or token source and a shadow rule.
- [ ] Motion declares a duration, an easing direction, and reduced-motion behavior.
- [ ] At least two product-specific anti-patterns are named in `DESIGN.md` Sec. 7.
- [ ] No BLOCKING design question remains open.
- [ ] Current `modern-web-guidance` guides were retrieved for applicable web
  capabilities, or the limitation and alternative project standard are recorded
  in root `DESIGN.md` when applicable, otherwise in the task/pattern evidence.

A draft design contract can exist during planning, but implementation requiring
an approved visual direction must wait for that approval.

## 2. Mechanical checks

Run `scripts/verify_blueprint.py docs` with every requested Markdown output as
`--file <path-relative-to-docs>`. The script checks applicable UI frontmatter,
root `DESIGN.md` location, required sections, companion links, concrete
viewport/state declarations, open BLOCKING markers, and required-evidence content.

The script also rejects design prose that cannot be executed: unobservable
adjectives in the principles and visual rules, a typography block without
size/weight roles or tabular figures, a color block without numeric contrast and
an accent budget, a spacing block without a base unit or shadow rule, a motion
block without a duration or reduced-motion rule, and a Sec. 7 with fewer than two
product anti-patterns. Gate codes: `[DESIGN-VAGUE]`, `[DESIGN-TYPE]`,
`[DESIGN-NUMERALS]`, `[DESIGN-CONTRAST]`, `[DESIGN-ACCENT]`, `[DESIGN-SPACING]`,
`[DESIGN-MOTION]`, `[DESIGN-ANTIPATTERN]`.

The script still does not judge visual quality, requirement completeness,
accessibility usability, or whether a screenshot matches the intended design.

## 3. Implementation hard gate

A UI task is not done until every applicable item passes or has an accepted waiver:

- [ ] The applicable feature UI contract or existing approved pattern was read;
      root `DESIGN.md` was also read when present or required by a `ui: true` feature.
- [ ] Existing tokens, components, and patterns were inspected before creation.
- [ ] No unapproved token, dependency, component fork, or visual exception exists.
- [ ] The primary user decision and action are clear.
- [ ] Every declared viewport and every declared state reference was rendered.
- [ ] No unapproved horizontal overflow or clipped primary content exists.
- [ ] DOM order and keyboard focus order remain logical.
- [ ] Keyboard operation and visible focus work.
- [ ] Labels, instructions, errors, and dynamic announcements are associated correctly.
- [ ] Contrast and non-color state cues meet the approved target.
- [ ] Reflow, zoom, text scaling, and target size meet the approved target.
- [ ] Reduced-motion and forced-colors behavior is covered when applicable.
- [ ] A canvas surface shows the 2D fallback when WebGL is unavailable.
- [ ] No idle animation, auto-rotation, or autoplay camera runs; motion starts on user action.
- [ ] Canvas values are readable as a table or list by keyboard alone.
- [ ] The contract's draw-call and first-interactive budget was measured, not assumed.
- [ ] No placeholder copy or invented production content remains.
- [ ] Screenshots, command results, and manual check evidence are attached.
- [ ] Independent visual review was completed by someone other than the author.
- [ ] Remaining deviations and their approver are reported.

## 4. Modern guidance compliance

At implementation start, read `modern-web-guidance` and run focused searches for
the actual capabilities being changed. Retrieve matching guides and record:

| Capability | Guide ID | Applied rule / fallback | Evidence | Exception / owner |
|---|---|---|---|---|
| <capability> | <id> | <specific rule> | <check> | <...> |

Follow guide fallback recommendations for features outside the project's Baseline
target. Do not add unrequested features only because a guide mentions them.

## 5. Independent visual review

Required for UI done: use a reviewer who did not author the implementation.
Review against the UI contract, not against an undefined personal taste. Any
waiver needs explicit user acceptance and a recorded reason.

| Area | Review question |
|---|---|
| Art direction | Does the result follow the recorded direction rather than a default look? |
| Identity | Does the screen carry the distinctive element, or could any competitor own it? |
| Intent | Does the composition read as deliberate (focal point, spacing rhythm, alignment) rather than assembled from components? |
| Hierarchy | Is the primary decision understandable before secondary content? |
| Density | Does the layout fit the task without decorative or missing content? |
| Consistency | Are approved tokens, components, and patterns used consistently? |
| Intentionality | Does each major visual choice support the product direction? |
| Content | Is the content realistic, specific, and free of placeholder filler? |
| Responsive | Does the layout adapt to content and container, not only device names? |
| States | Are loading, empty, error, success, disabled, and focus states usable? |
| Accessibility | Can keyboard and assistive-technology users complete the task? |
| Craft | Are alignment, spacing, typography, and interaction details coherent? |

Use severity instead of relying only on a numeric aesthetic score:

| Severity | Meaning | Release rule |
|---|---|---|
| Blocker | Primary flow, required state, or access is broken | Must fix |
| Major | Hierarchy, consistency, responsiveness, or accessibility is materially weak | Must fix before done |
| Minor | Non-critical polish or copy issue | Needs explicit acceptance |

Anti-patterns in `DESIGN.md` are review triggers grounded in the product. They
are not universal bans; an approved exception needs a recorded reason.

### Slop checklist (binary, per screen)

Answer each with yes or no; a no is a Major unless the contract records why.

1. Does every visible number carry a unit and a period?
2. Does each chart answer one question named in the contract?
3. Is there exactly one accent, used at most three times, and never as decoration?
4. Are there at most two type sizes and two weights inside one component?
5. Do all gaps come from one spacing scale, with no stray 13px or 18px?
6. Does the page avoid a hero that repeats the cards, three equal feature cards,
   gradient or glass decoration, and emoji used as icons?
7. Is every state real: loading mirrors the layout, empty names the next action,
   error names the cause and the retry?
8. Is every value readable without colour, without hover, and without animation?
9. Is there any animation or motion without a state change to explain it?
10. Would removing the illustration, icon, or 3D layer remove information? If not,
    it is decoration and does not belong in the product surface.
11. Can each major visual choice name the art-direction row it implements?
12. Does the screen show the recorded distinctive element without decorating it
    away?

## 6. Repair loop

1. Render and capture the required evidence.
2. Record failures with severity and the acceptance criterion they violate.
3. Fix the highest-severity issues first.
4. Re-render and re-check the affected viewport/state and regressions.
5. Stop after two repair iterations. If Blocker or Major issues remain, escalate
   to the design approver or a stronger reviewer instead of generating random
   new visual directions.

## 7. Evidence report

| Check | Result | Evidence |
|---|---|---|
| Mechanical UI contract | PASS / FAIL / WAIVED / N/A | <command and files> |
| Viewports and states | PASS / FAIL / WAIVED / N/A | <artifacts> |
| Component/token reuse | PASS / FAIL / WAIVED / N/A | <diff/review> |
| Keyboard and accessibility | PASS / FAIL / WAIVED / N/A | <manual/automated evidence> |
| Independent visual review | PASS / FAIL / WAIVED | <reviewer and findings> |
| Art direction conformance | PASS / FAIL / WAIVED | <direction rows met, and the reviewer> |
| Modern guidance | PASS / FAIL / WAIVED / N/A | <guide IDs and fallbacks> |

Give a reason for every `N/A` and an approver for every `WAIVED`. Automated
accessibility scores and screenshots alone do not prove usability.
