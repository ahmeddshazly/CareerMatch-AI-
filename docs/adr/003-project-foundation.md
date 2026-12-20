# ADR-003 — Project foundation

- Date: 19 December 2026
- Status: Accepted by maintainer for Sprint 1 implementation
- Continues ADR-001 and ADR-002; changes delivery sequencing, not the approved stack.

## Context

The repository starts with documentation only. Sprint 1 needs a reproducible, testable platform before authentication or candidate data is introduced. Previous documents grouped infrastructure, parsing and scoring tests into the same first sprint. The maintainer approved a foundation-only sprint with seven tasks; functional requirements remain unchanged and move to subsequent sprints.

## Decisions

1. Keep Next.js/React/TypeScript, Python/FastAPI/Pydantic, PostgreSQL, SQLAlchemy, Alembic, Docker and GitHub Actions. One FastAPI deployment is the modular monolith; Next.js handles presentation. Do not duplicate domain logic in Next.js.
2. Maintain `frontend/` and `backend/` with independent dependency manifests and locks. Use npm and uv. Pin compatible runtime versions in `.nvmrc` and `backend/.python-version`; use the same versions in CI. Add feature modules only when implemented, with no empty services or generic repository layer.
3. Use App Router, strict TypeScript, basic CSS and native fetch. The first UI is an accessible status page with loading, ready, unavailable and retry behavior. It makes a browser request to FastAPI; the public API origin is not a secret. Do not add a UI framework, state manager or generated API client for one endpoint.
4. Run PostgreSQL and FastAPI through Compose; run Next.js locally. Use a named database volume and localhost-only development ports. The API container runs as non-root. Secrets stay outside images and Git. No deployment is configured.
5. Start with synchronous SQLAlchemy and Psycopg 3. Synchronous FastAPI route functions keep blocking database work off the event loop. Share an engine/session factory, not sessions; close sessions on all exits, and make transaction commits explicit. Async access is deferred until a measured need.
6. Bootstrap a private `careermatch` schema and a dedicated non-superuser development application role. The local role owns its schema so it can also run migrations. Separate runtime/migration grants are required before production deployment; Sprint 1 does not claim production credential isolation. Alembic has an empty baseline and owns schema evolution. No business tables or `create_all()` startup path. Migrations run explicitly and must succeed before release.
7. `GET /api/v1/health` is public readiness, with a bounded `SELECT 1`; database failure returns sanitized HTTP 503. `GET /api/v1/health/live` is public liveness and does not query PostgreSQL. Readiness is a connectivity check, not a schema-drift or business-readiness guarantee. CI separately verifies migration state.
8. Use Pydantic settings for typed backend configuration, explicit CORS origins, bounded database timeouts and secret-safe validation. Commit only placeholder `.env.example` files. CI uses disposable PostgreSQL data and no production credentials. Generate request IDs and log only operational metadata, not request bodies, headers, query strings or settings.
9. Use Pytest/HTTPX, Ruff and mypy for Python; ESLint, Prettier, TypeScript, Vitest/Testing Library and one Playwright smoke flow for the frontend. CI checks both apps, PostgreSQL migrations/integration tests and the backend image. Use read-only workflow permissions and pinned action revisions. No push, merge or deployment is part of this implementation.

## Trade-offs

Two runtimes require two lockfiles and CI jobs but preserve the selected ecosystems. Synchronous persistence simplifies sessions and migrations; it is not a claim about future analysis throughput. Local schema ownership keeps development simple, while production least privilege remains a release requirement. An empty migration baseline validates migration plumbing without introducing unused business schema. Health endpoints intentionally disclose little; diagnostics remain sanitized operational logs. uv is an additional development tool, justified by Python runtime/dependency locking and consistent local/CI installs.

## Deferred work

Authentication, uploads, parsing, ATS scoring, LLM integrations, private object storage, job discovery, reminders, MCP and analytics remain in their approved roadmap increments. No queues, caches, vectors, agents or microservices are added. SRS requirements and feature acceptance criteria are preserved.

## Verification

The seven measurable task gates are in [Sprint_1.md](../Sprint_1.md). Record commands actually run and any unavailable checks; do not treat configured CI or unexecuted tests as passing evidence.
