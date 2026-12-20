# Sprint 1 — Project foundation

Approved scope: the seven tasks below. The smallest working slice is browser → FastAPI readiness → PostgreSQL. No authentication, candidate data, parser, scoring, LLM or other business logic is implemented. SRS functional requirements and acceptance criteria remain unchanged; Roadmap.md assigns their subsequent sprints. ADR-003 records the architectural decisions.

## 1. Initialize frontend and backend

- Next.js starts and serves the root page; `npm run build` and `npm run typecheck` exit 0 without a database or API.
- FastAPI imports without connecting to PostgreSQL; its OpenAPI document is available after startup.
- npm and uv lockfiles are checked in; clean `npm ci` and `uv sync --locked` reproduce the environments.
- Runtime versions are declared and reused in CI. The UI status behavior is completed with task 5.

Suggested commit: `feat: initialize Next.js and FastAPI applications`.

## 2. Establish repository boundaries

- One backend app contains API transport, settings/logging and database infrastructure in separate packages.
- No business modules, SDK adapters, generic repositories or unused framework directories are scaffolded.
- Tests/imports work from documented directories without manual PYTHONPATH configuration.
- README and Architecture.md describe the actual structure and commands; environment/build artifacts are ignored.

Suggested commit: `chore: establish modular monolith repository conventions`.

## 3. Configure PostgreSQL and Compose

- Compose configuration validates; PostgreSQL becomes healthy and the backend image builds and runs as non-root.
- Database bootstrap creates a private application schema and a non-superuser application role; the API does not receive administrator credentials.
- Published development ports bind to loopback. Named-volume data survives ordinary restarts; destructive reset is explicitly documented.
- Backend readiness becomes unavailable during database outage and recovers after restart (completed with task 5).

Suggested commit: `build: add PostgreSQL and backend Docker Compose services`.

## 4. Set up SQLAlchemy and Alembic

- Real PostgreSQL tests verify `SELECT 1`, explicit commit, rollback after an exception and released connections.
- `alembic upgrade head` on an empty bootstrapped database, repeated upgrade, downgrade to base and re-upgrade all succeed.
- Exactly one Alembic head exists; only the migration version table remains after tests. No business tables are created.
- `alembic check` detects no pending model changes. Migrations use validated settings, not committed credentials.

Suggested commit: `feat: configure SQLAlchemy sessions and Alembic baseline`.

## 5. Add operational health and status UI

- `/api/v1/health` returns exactly HTTP 200 with `{"status":"ok"}` when a database query succeeds.
- Database unavailable/timeout conditions produce HTTP 503 with the documented error envelope and a server-generated request ID; no exception text or secrets escape.
- `/api/v1/health/live` returns HTTP 200 independently of database availability.
- Pool acquisition, connection establishment and statement execution each have finite configurable timeouts; tests cover failure behavior, and a real unavailable-database check finishes within 10 seconds under default settings on the local/CI network.
- Frontend tests cover loading, success, HTTP/network/invalid-response failure and successful retry. One browser smoke test reaches the real backend and PostgreSQL.

Suggested commit: `feat: add database readiness and accessible status page`.

## 6. Validate configuration and protect secrets

- Missing/invalid required settings fail with field names and safe corrective guidance; supplied values are omitted from errors/logs.
- Environment variables override local dotenv values; examples contain placeholders only for secrets. Browser configuration contains only the public API URL.
- CORS allows the configured origin and rejects unlisted origins. Request logs contain ID, method, route template, status and duration, without bodies, query strings or credential values.
- `.env` files, dependencies and generated output are excluded from Git and Docker build contexts; no production secrets are needed for tests.

Suggested commit: `feat: validate environment configuration and sanitize operational logs`.

## 7. Automate verification

- Frontend: `npm run lint`, `npm run format:check`, `npm run typecheck`, `npm test` and `npm run build` exit 0.
- Backend: `uv run ruff check .`, `uv run ruff format --check .`, `uv run mypy app`, and unit/integration Pytest commands exit 0.
- CI runs on pull requests and pushes to main with read-only permissions, pinned actions and job timeouts. PostgreSQL is disposable; CI applies migrations before integration/browser checks.
- The backend image builds, Compose validates and the Playwright smoke test passes against the real stack. Failures produce failed jobs; no deployment job exists.
- README documents clean setup, checks, migrations, shutdown and troubleshooting. Verification reports separate actual results from checks blocked by missing tools.

Suggested commit: `ci: verify frontend backend migrations and foundation smoke flow`.

## Dependency purposes

Next.js/React/React DOM supply routing and rendering; TypeScript/type declarations provide static UI checks. FastAPI/Pydantic define HTTP contracts; Uvicorn runs ASGI; pydantic-settings validates configuration. SQLAlchemy manages database connections/transactions and mapping; Psycopg 3 supplies the PostgreSQL driver; Alembic versions schema changes. npm and uv lock/install dependencies. Docker/Compose run local services and GitHub Actions executes checks.

Pytest and HTTPX test API behavior; Ruff formats/lints Python; mypy checks types. ESLint with Next.js rules checks frontend code; Prettier formats it; Vitest, Testing Library and jsdom test user-visible UI behavior; Playwright verifies the browser-to-database path. All test/lint tools are development dependencies. No extra production integration is added.

## Completion record

Implementation recorded on 19 December 2026 on `feat/sprint-1-foundation`. All seven tasks have code/configuration and documentation. Container execution and hosted CI gates remain unverified; this is not a claim that the full sprint definition of done has passed. No authentication, parsing, scoring, LLM or other business feature was implemented. SRS.md and ADR-001/002 were unchanged. No commits, pushes, merges or deployments were performed.

| Task | Actual verification | Remaining limitation |
|---|---|---|
| 1. Applications | Clean locked installs; frontend production build and type check; OpenAPI test without database connection | None found in these checks |
| 2. Boundaries | Reviewed file layout; `git diff --check`; `.gitignore` checks for environments/dependencies/build artifacts | Future module boundaries need review as features arrive |
| 3. Compose | Both Compose configurations validate; bootstrap syntax check; the bootstrap ran successfully against isolated PostgreSQL 17.12 | Docker daemon is unavailable: image build, container user/startup and Docker volume recreation were not executed locally |
| 4. Persistence | PostgreSQL integration tests verify role privileges, commit/rollback, connection cleanup, statement timeout, repeated upgrade, downgrade/re-upgrade and no model drift | Containerized migration execution awaits Docker/CI |
| 5. Health/UI | Unit and real-DB health tests; eight UI tests; one Chromium browser smoke test; live PostgreSQL stop/restart produced readiness 200 → 503 → 200 while liveness stayed 200 | Readiness checks connectivity, not schema currency or production readiness |
| 6. Configuration | Tests for missing/invalid settings, placeholders, dotenv precedence, CORS, sanitized errors and request logs | Production secret infrastructure and separate runtime/migration grants are deferred |
| 7. Automation | Frontend lint/format/types/build; Python Ruff/mypy; 21 backend unit tests, 6 PostgreSQL integration tests, 8 frontend component tests, 1 browser smoke test; actionlint | GitHub-hosted CI has not run: no GitHub CLI is installed and no changes were pushed |

Commands actually run included:

- Frontend: `npm ci --offline --cache /private/tmp/careermatch-npm-cache`, `npm run lint`, `npm run format:check`, `npm run typecheck`, `npm test`, `NEXT_TELEMETRY_DISABLED=1 npm run build`, and `npm run test:e2e`.
- Backend: `uv sync --locked --reinstall --offline`, `uv run ruff check .`, `uv run ruff format --check .`, `uv run mypy app`, `uv run python -m pytest tests/unit -q`, `uv run alembic heads`, and `.venv/bin/python -m pytest tests/integration -q` against the disposable PostgreSQL instance. Integration tests invoked Alembic upgrade/check/downgrade/re-upgrade directly.
- Infrastructure: temporary Compose CLI `config --quiet` for development and test configurations; `sh -n infra/postgres/init-app.sh`; `actionlint`; `python3 scripts/check_health.py` and its `--unavailable` variant during a live database restart; `git diff --check` and an unchanged-file diff for SRS.md and historical ADRs.

The host used nvm's existing Node 26.10.0. uv, Python 3.13.18, PostgreSQL 17.12, Chromium and validators were isolated temporary validation tools, not system installations. The temporary database and API/frontend servers were stopped after validation. The native PostgreSQL test is not a substitute for Docker image/volume verification.

Failures found and fixed: Alembic reflection initially treated its version table as model drift; migrations now use an explicit schema filter with a stable default search path. The restricted database role denied SQL temporary tables; the transaction test now creates and drops a test-only table inside its permitted schema. TypeScript was pinned to 6.0.3 to satisfy the selected Next.js lint configuration's peer range, and frontend route type generation is part of the type-check command.

Known tooling notes: npm marks the compatible ESLint 9.39.5 dependency deprecated; upgrade the Next.js lint toolchain together after verifying compatibility. The clean install also reported an unapproved optional macOS `fsevents` install script; no approval/bypass was applied and the checks above passed. Dependency installations reported no npm audit vulnerabilities, which is not a security guarantee.

Next verification: with a working Docker engine, run the README's Compose startup/migration/browser commands and the CI smoke job's outage/container-recreation checks. After an explicitly authorized push, inspect all GitHub Actions jobs. Ownership tests begin in Sprint 2 when owner-scoped resources exist; the SRS core-business coverage target is not claimed for this infrastructure-only sprint.
