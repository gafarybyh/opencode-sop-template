# Stack — Backend testing strategy (any server-side stack)

The UI gates (G4/G5/G6) cannot see a server. A backend needs its own evidence,
and "the API works" must be an exit code, not an assertion. This file is the
shared contract; the stack file (node-api / python / go / rust) supplies the
exact commands.

## The one-command gate

`node .opencode/scripts/qa-api.mjs --dir <backend-dir>` — the backend's G2+G3
equivalent of `qa-gate`. It:

1. runs the project's tests and requires **0 failures, > 0 tests**;
2. runs coverage and enforces a **line-coverage floor** (default 70%, TRD target);
3. boots the **real HTTP server** on an ephemeral port and hits a declared
   **smoke contract** (`qa-api.config.json`) over a real socket — status codes
   must match, including 404 and 401 when the API has auth;
4. scans shipped source for **hardcoded secrets** (test fixtures are skipped).

It is **polyglot**: `framework` in the config (`node` | `python` | `go` | `rust`)
selects the default test/coverage commands and parser. Rust has no built-in
coverage command, so its config must name an existing runner such as
`cargo llvm-cov`. Missing coverage is INCOMPLETE, never a pass.

Exit `0`/`1`/`3` like `qa-gate`. A missing test runner, a server that never
becomes ready, or a smoke check that cannot run is **INCOMPLETE (3)** — never a
silent PASS. It writes `.opencode/api-status/<backend>.json` (with a `srcHash`), and the
pre-commit hook blocks a stale/missing backend gate when `qa-api.config.json`
exists — the same enforcement the UI gets from `gate-status.json`.

## Required build output: `qa-api.config.json` (do not skip)

The moment a backend exists, it **must** carry a `qa-api.config.json` in its
root. This is not optional and not a later chore: without it `qa-api` cannot
boot the server, G3b cannot pass, and the pre-commit hook cannot protect the
backend. Treat it as a build output of the backend, like `package.json`.

Rules the agent must follow:
- Create it in the **same change** that adds the server/route/schema.
- `framework` is `node` (default) or `python`; it selects pytest vs `node --test`
  and the output parser. Set it correctly or the gate cannot read the results.
- `start` is the exact command that boots the server; use `${PORT}` where the
  port goes (the gate substitutes a free one). `readyPath` is a URL that returns
  < 500 once it is up.
- `smoke` MUST include at least: one 200 happy path, one 400 invalid input,
  one 404 unknown resource, and one 401 on a protected route (if the API has
  auth). These are the paths a screenshot/unit test alone will not prove. When
  the API has no auth yet, delete the 401 row and say so in the handoff; never
  fake a protected route.
- Keep it in sync: a new route or a changed start command updates this file
  in the same commit, or the smoke silently tests a stale surface.

Starter (copy, then adjust):

`qa-api.config.json` lives in the backend dir:

Node (default):

```json
{
  "framework": "node",
  "start": ["node", "src/index.mjs"],
  "readyPath": "/api/products",
  "coverageMin": 70,
  "smoke": [
    { "method": "GET", "path": "/api/products", "expect": 200 },
    { "method": "POST", "path": "/api/products", "body": {}, "expect": 400 },
    { "method": "GET", "path": "/api/products/nope", "expect": 404 },
    { "method": "GET", "path": "/api/admin/products", "expect": 401 }
  ]
}
```

Python (FastAPI / Flask / Django):

```json
{
  "framework": "python",
  "test": ["python", "-m", "pytest"],
  "coverage": ["python", "-m", "pytest", "--cov=app", "--cov-report=term"],
  "start": ["python", "-m", "uvicorn", "server:app", "--port", "${PORT}"],
  "readyPath": "/health",
  "coverageMin": 70,
  "smoke": [
    { "method": "GET", "path": "/api/items", "expect": 200 },
    { "method": "POST", "path": "/api/items", "body": {}, "expect": 400 },
    { "method": "GET", "path": "/api/items/nope", "expect": 404 },
    { "method": "GET", "path": "/api/admin/items", "expect": 401 }
  ]
}
```

Go:

```json
{
  "framework": "go",
  "test": ["go", "test", "./..."],
  "coverage": ["go", "test", "-cover", "./..."],
  "start": ["go", "run", "./cmd/server"],
  "readyPath": "/health",
  "coverageMin": 70,
  "smoke": [
    { "method": "GET", "path": "/api/items", "expect": 200 },
    { "method": "POST", "path": "/api/items", "body": {}, "expect": 400 },
    { "method": "GET", "path": "/api/items/nope", "expect": 404 },
    { "method": "GET", "path": "/api/admin/items", "expect": 401 }
  ]
}
```

Rust requires an explicit coverage runner because Cargo does not ship one. Use
the project's existing `cargo llvm-cov` or equivalent command; missing coverage
is INCOMPLETE, never a pass:

```json
{
  "framework": "rust",
  "test": ["cargo", "test"],
  "coverage": ["cargo", "llvm-cov", "--summary-only"],
  "start": ["cargo", "run", "--bin", "server"],
  "readyPath": "/health",
  "coverageMin": 70,
  "smoke": [
    { "method": "GET", "path": "/api/items", "expect": 200 },
    { "method": "POST", "path": "/api/items", "body": {}, "expect": 400 },
    { "method": "GET", "path": "/api/items/nope", "expect": 404 },
    { "method": "GET", "path": "/api/admin/items", "expect": 401 }
  ]
}
```

A throwaway `DB_PATH` is passed to the server only when `start`/`env` references
`${DB_PATH}` — an app with its own data dir is left alone.

## What a backend change must prove (G2 + G3)

- [ ] Build / typecheck / lint pass (stack file **Verify**).
- [ ] **Unit tests** for pure logic (validation, totals, state transitions).
- [ ] **Integration tests** that hit the real HTTP surface (not mocks of your own
      handler): happy path, invalid input (400), unknown resource (404), and
      auth-required (401) for every protected route.
- [ ] **Coverage** ≥ the TRD target on business logic (default 70% line).
- [ ] **Migration** applies cleanly to an empty DB and is reversible (see below).
- [ ] No hardcoded secret; config read from env/settings.

## Database & migrations

- One migration per change; never edit an applied migration. A schema change
  ships an up and down migration. If the stack cannot express down-migrations,
  ship a written rollback plan instead; saying "forward-only" without recovery
  steps is not enough.
- A schema change ships with: the migration, the seed update if needed, and a
  test that exercises the new column/constraint (CHECK, FK, unique).
- Prove it: apply migrations to a fresh DB in the test run, then run the suite
  against it. `qa-api` boots the server against a throwaway DB, so a broken
  migration fails the gate.
- The schema in `docs/BACKEND_SCHEMA.md` is authoritative. A code-vs-doc
  mismatch is a review question — report it, do not silently "fix" one side.

### Engine note (honest)

The reference implementation built while validating this template runs on
**`node:sqlite` (built-in, Node ≥ 22.5)** as a *runnable stand-in* for the documented
**PostgreSQL 16**. SQLite exercises the same HTTP + SQL + constraint logic without
requiring a Postgres server or Docker. It is not a Postgres substitute for
production: no real connection pooling, `ILIKE` vs `LIKE`, enum types, or
`timestamptz`. When the real stack is available, swap the driver and re-run
`qa-api` against Postgres; the gate contract is unchanged.

## Supply chain

Run before shipping when dependencies changed (Gate 2):

- `npm audit --audit-level=high` / `pnpm audit --audit-level high`
- `pip-audit` (Python), `govulncheck ./...` (Go), `cargo audit` (Rust)
- No new dependency for a few lines of code; if added, it is pinned and audited.
