# SOP - Code Quality (structure, clean code, reuse)

Read before adding a module or changing the structure of an existing one. This
file owns code structure and the size budgets. [QUALITY_GATE.md](QUALITY_GATE.md)
owns when the check must pass; [DEVELOPMENT.md](DEVELOPMENT.md) owns the phase
order. Existing project layout and framework conventions win over the generic
guidance here - never reorganize a project into another folder scheme.

## Read map

| Need | Section |
|---|---|
| Size limits and the checker | Sec. 1 |
| Responsibility and boundaries | Sec. 2 |
| Splitting a godfile | Sec. 3 |
| Functions and naming | Sec. 4 |
| Reuse without premature abstraction | Sec. 5 |
| Refactor safety and tests | Sec. 6 |
| Which gate/phase runs what | Sec. 7 |

## 1. The floor - budgets (checked by `code-health.mjs`)

| Concern | Soft (WARN) | Hard (FAIL) |
|---|---|---|
| Source file length | 300 lines | 500 lines |
| Function / method length | 40 lines | 80 lines |

```bash
rtk node .opencode/scripts/code-health.mjs                      # whole project source
rtk node .opencode/scripts/code-health.mjs --files src/a.ts,src/b.tsx
rtk node .opencode/scripts/code-health.mjs --json               # machine-readable
```

Exit `0` = no FAIL (WARNs are still listed)  -  `1` = at least one FAIL  -  `2` =
cannot run (bad config or unreadable path). Generated files (header says
generated), minified files, vendored/build output, fixtures, snapshots and the
`.opencode/` tooling folder are skipped.

- **WARN** - fix it in the current change when the fix is local and safe;
  otherwise list it as remaining work. Do not add a new concern to a WARN file.
- **FAIL** - split before marking the change Done. Never append lines to a file
  that is already over the hard cap; split it first.
- **Overrides** - `.opencode/code-health.json` may set `warnFileLines`,
  `maxFileLines`, `warnFunctionLines`, `maxFunctionLines` and `ignore` (path
  globs). Use it to name a legacy exception (with a reason in the commit or
  ADR), never to avoid splitting a new file. Invalid config blocks the check.
  ```json
  {"maxFileLines": 500, "ignore": ["src/legacy/**"]}
  ```

## 2. One responsibility per unit

- **The godfile test:** state the file's job in one sentence. If the sentence
  needs "and", the file has more than one responsibility. Split it.
- **Separate by reason to change:** rendering (component)  -  state/effects
  (hook, composable, store slice)  -  data access (service/repository)  -  pure
  domain rules  -  formatting/parsing helpers  -  types and constants. A component
  never talks to the database or builds raw URLs; a util never renders JSX.
- **Organize by feature/domain first**, then by responsibility inside it. Follow
  the framework's own convention (App Router folders, Flutter feature modules,
  Go packages, NestJS modules); do not invent a generic `utils/` layer.
- **Dependency direction is one-way:** feature -> shared -> core/types. Shared
  code never imports a feature. No circular imports.
- **Shared code lives in a shared module**, not copied into each feature.

## 3. Splitting a godfile (playbook)

1. List the jobs the file does now; choose split boundaries by **reason to
   change**, not by line count.
2. Move pure logic into domain/helper modules; leave orchestration (fetch, I/O,
   wiring) in the caller.
3. Extract a cohesive UI block into its own component file with one primary
   export; move its state/effects into a hook/composable.
4. Move pieces used by two or more features into the shared layer.
5. Update imports in the same change. If external consumers import the old
   path, keep a thin re-export at the old path instead of a new barrel layer.
6. Run the behavior tests before and after. A split refactor must not change
   observable behavior.
7. **A big split is its own change.** `classify.mjs` sets the class from the
   diff; creating new UI files can raise it to D. Do not lower it and do not
   hide a large refactor inside a feature change (AGENTS: one concern).

Anti-pattern: moving everything into one `utils.ts`, `helpers.ts` or
`common.ts`. That is a godfile under a new name - split by domain.

## 4. Functions and naming

- One job per function, one level of abstraction; the name says what it returns
  or does (`calculateInvoiceTotal`, not `processData`).
- Prefer guard clauses and early returns; keep nesting shallow (about three
  levels). No nested ternaries.
- Three positional parameters at most; beyond that pass a named options object.
  A boolean parameter that switches behavior is a sign to split the function.
- Pure functions for transformations; push side effects (network, storage,
  timers, DOM) to the edges behind one small service per dependency.
- Do not mutate parameters or shared module state; return new values.
- Handle errors at boundaries: fail fast, never an empty `catch`, never swallow
  a failure; preserve the cause. No floating promises.
- No dead code, commented-out code, debug prints, unused exports/imports, or
  `TODO` without an owner and a reason.
- Naming follows the stack/project convention (components `PascalCase`, hooks
  `useX`, files as the project already writes them); avoid abbreviations except
  domain terms.
- Comments explain **why**, not what; if code needs a what-comment, rename or
  extract instead.

## 5. Reuse without premature abstraction

- Before writing a helper, search the repo (`graphify query`, existing services,
  UI library) for the existing one. Rewriting an existing helper is a review
  finding.
- Extract to shared when the same logic is needed in a second place **and**
  would change for the same reason. Two similar blocks that only look alike can
  stay separate until the third use.
- One abstraction per real current need. No generic "manager" with a single
  caller and unused options.
- No new dependency for a small utility; use the standard library or an
  existing package already in the project.

## 6. Refactor safety and tests

- Refactor to make the change safe when the target file blocks it - but keep
  the refactor and the behavior change separate unless the slice needs both.
- Tests live where the project already keeps them; a new module gets tests for
  its rules and edge cases. Pure rules get table-driven tests.
- Do not split code that is generated, a single-file script under the hard cap,
  or a declarative data table that is clearer in one place.

## 7. Where this is enforced

| Phase / gate | Action |
|---|---|
| Phase 4 (build guardrails) | Give each new file one responsibility; keep it inside the budgets. |
| Phase 5a / 5b | `rtk node .opencode/scripts/code-health.mjs --files <changed source files>`; FAIL blocks, WARN is fixed or listed. |
| G1 (QUALITY_GATE) | No FAIL on changed source files; WARNs accounted for. |
| G7 (`reviewer`) | Reviews structure, reuse and godfiles as a priority item. |
| Planner spec | Names each file and its responsibility; plans a split when a budget would be crossed. |
