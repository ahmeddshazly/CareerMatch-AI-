<div align="center">

# CareerMatch AI

**Find the right jobs. Understand your fit. Apply with confidence.**

An AI-powered job application workspace that turns a candidate's experience into
evidence-based job matches, tailored CVs, and organized applications.

![Status](https://img.shields.io/badge/status-in%20development-EAB308)
![Frontend](https://img.shields.io/badge/Next.js-TypeScript-000000)
![Backend](https://img.shields.io/badge/FastAPI-Python-009688)
![Database](https://img.shields.io/badge/PostgreSQL-4169E1)
![AI](https://img.shields.io/badge/AI-OpenAI-412991)

[Features](#features) · [Architecture](#architecture) · [Roadmap](#roadmap) · [Documentation](#documentation)

</div>

---

## Overview

Job hunting involves more than finding a vacancy. Candidates need to understand
how their CV is parsed, identify missing evidence, tailor their experience to each
role and keep track of their applications across multiple platforms.

CareerMatch AI brings these workflows together in one place. Rather than relying
on generic AI-generated CVs, it builds a structured profile of the candidate's
actual experience and uses that evidence to guide each application.

**Project status:** In development. The architecture and requirements are
documented; the features below describe the intended product, not a live service.

## Features

| Core workflow | Description |
| :--- | :--- |
| **CV analysis** | Upload PDF or DOCX files, extract structured experience and receive an explainable ATS compatibility score with actionable recommendations. |
| **Job matching** | Compare a CV against a job description, distinguish required and preferred skills, and identify matched, partial and missing evidence. |
| **Candidate knowledge base** | Discover relevant experience missing from the CV, confirm it with the candidate and reuse verified facts across applications. |
| **Intelligent CV tailoring** | Rewrite and prioritize relevant achievements without inventing skills, employment history or metrics. Review changes and export approved versions as PDF or DOCX. |
| **Application tracking** | Organize jobs by application status and keep the exact CV version associated with each submission. |

### Planned extensions

- **Job discovery:** Find, normalize, deduplicate and rank opportunities from authorized job-search integrations.
- **Application writing:** Generate evidence-backed cover letters and answers to application questions.
- **Follow-up reminders:** Identify applications that need attention and prepare drafts for the candidate to review.
- **MCP integration:** Expose scoped CareerMatch capabilities to compatible AI assistants through the Model Context Protocol.
- **Application intelligence:** Analyze response rates, interview conversion, CV versions and signs of potentially stale or duplicate listings.

Listing-quality signals are indicators, not proof that a vacancy is fraudulent.
The candidate retains control over application decisions and external submissions.

## How it works

```mermaid
flowchart TD
    A["Upload CV"] --> B["Parse and analyze"]
    B --> C["ATS feedback"]
    D["Add job description"] --> E["Extract requirements"]
    B --> F["Match candidate evidence"]
    E --> F
    F --> G["Score and explain gaps"]
    G --> H["Confirm additional experience"]
    H --> I["Generate tailored CV"]
    G --> I
    I --> J["Review and approve"]
    J --> K["Export and track application"]
```

The ATS compatibility score evaluates document structure and parseability. The
job match score evaluates evidence against a specific vacancy. These are separate,
explainable product scores, not predictions of a proprietary employer ATS or
guarantees of an interview.

## Architecture

CareerMatch AI uses a **modular monolith** with clear domain boundaries. This
keeps initial development and deployment simple while allowing individual
workloads to evolve independently if usage and measurements justify it.

```mermaid
flowchart LR
    U["Candidate"] --> UI["Next.js web app"]
    UI --> API["FastAPI application"]
    AUTH["Supabase Auth"] --> UI
    API --> AUTH
    subgraph Core["Backend domain modules"]
        DOC["Documents and ATS"]
        JOB["Jobs and matching"]
        KB["Candidate knowledge"]
        TAILOR["CV tailoring"]
        TRACK["Applications"]
    end
    API --> Core
    Core --> DB[("PostgreSQL")]
    DOC --> STORAGE["Private document storage"]
    Core --> LLM["LLM provider adapter"]
    LLM --> AI["OpenAI API"]
    MCP["MCP clients - planned"] -.-> API
```

### Engineering principles

- **Evidence before generation:** AI-generated claims must trace back to source documents or candidate-confirmed facts.
- **Deterministic scoring:** Versioned rules and normalized inputs make scores reproducible and deductions explainable.
- **Reliability by design:** Explicit validation, failure handling and idempotent analysis requests.
- **Privacy by default:** Owner-scoped data access, private document storage and controlled AI data handling.
- **Measured AI quality:** Evaluation datasets, regression tests and checks for unsupported claims, extraction accuracy and match quality.

## Technology stack

| Layer | Technologies |
| :--- | :--- |
| Frontend | Next.js, React, TypeScript |
| Backend | Python, FastAPI, Pydantic |
| Database | PostgreSQL, SQLAlchemy, Alembic |
| Authentication | Supabase Auth |
| AI | OpenAI API, structured outputs, provider abstraction |
| Storage | Private object storage, local development adapter |
| Delivery | Docker, GitHub Actions |
| Target deployment | Vercel frontend, containerized backend |

These are the selected architecture technologies. Additional infrastructure such
as queues, vector databases or Kubernetes will be introduced only when justified
by functional requirements or measured bottlenecks.

## Roadmap

### Core release

| Milestone | Target |
| :--- | :--- |
| Sprint 1 | Project foundation, database connectivity, health checks and CI |
| v0.1 / Sprint 2 | Authentication, CV upload and parsing on the foundation |
| v0.2 | ATS analysis and recommendations |
| v0.3 | Job description matching and gap analysis |
| v0.4 | Candidate knowledge base |
| v0.5 | CV tailoring, review and export |
| v1.0 | Application tracking, evaluation, security and deployment |

### Beyond v1.0

Application writing and reminders → MCP integration → external job discovery →
application analytics and listing-quality signals.

See the [release roadmap](docs/Roadmap.md) for milestones, dependencies and release gates.

## Getting started

Sprint 1 establishes the foundation. The feature descriptions above remain the
intended product; no authentication or candidate-data endpoints are implemented.

The repository has two independently managed applications:

- `frontend/app/` owns Next.js routes; `components/` and `lib/` hold UI behavior and HTTP access as needed.
- `backend/app/main.py` composes FastAPI; `api/`, `core/` and `db/` hold operational routes, configuration/logging and persistence infrastructure.
- `backend/migrations/` owns versioned database changes; tests live beside each application.
- Future domain modules belong in `backend/app/modules/<feature>/` and are added with their roadmap increment.

Use the repository's `.nvmrc` (`nvm use`) for Node and `backend/.python-version`
for Python. Install frontend dependencies with `npm ci` in `frontend/`; install
backend dependencies with `uv sync --locked` in `backend/`. Commands run from
those directories without setting PYTHONPATH. npm and uv use separate lockfiles;
no monorepo orchestrator or extra workspace package is needed.

### Local startup

Prerequisites: nvm, uv 0.14.0, and a working Docker engine with Compose v2 or newer.
The pinned Node version is 26.10.0 and Python is 3.13.18. `uv sync` can install
the pinned Python runtime. PostgreSQL 17.12 runs in Compose; no host PostgreSQL
installation is needed.

From the repository root:

```sh
nvm install
nvm use
cp .env.example .env
cp frontend/.env.example frontend/.env.local
```

Edit the root `.env`: replace both password placeholders with different local
passwords. The administrator password is given only to PostgreSQL; the backend
receives the application password. Do not commit these files or print resolved
Compose configuration, which includes environment values.

```sh
docker compose config --quiet
docker compose up --build --wait
docker compose exec -T backend alembic upgrade head
cd frontend
npm ci
npm run dev
```

Open http://127.0.0.1:3000. The status page calls the API at
http://127.0.0.1:8000/api/v1/health and shows whether a PostgreSQL query succeeds.
Liveness is at `/api/v1/health/live`; the API contract is at
http://127.0.0.1:8000/docs. These operational routes are public. Readiness does
not verify schema currency, so apply migrations explicitly before using a new release.

If ports are occupied, change `POSTGRES_PORT` or `API_PORT` in the root `.env`.
Update `NEXT_PUBLIC_API_BASE_URL` in the frontend environment when the API port
changes. Public Next.js values are embedded at build time: rebuild after changing them.

### Host backend development and migrations

Use this instead of the Compose backend when editing Python with live reload.
Stop that service first to free port 8000, keeping PostgreSQL running:

```sh
docker compose stop backend
cd backend
cp .env.example .env
uv sync --locked
```

Set `DB_PASSWORD` in `backend/.env` to the root `APP_DB_PASSWORD`, and set
`DB_PORT` to the published PostgreSQL port. Host code connects to `127.0.0.1`;
the container connects to `db` on port 5432.

```sh
uv run alembic upgrade head
uv run uvicorn app.main:create_app --factory --host 127.0.0.1 --port 8000 --reload --no-access-log
```

For a future model change, create a reviewed revision with
`uv run alembic revision --autogenerate -m "describe the schema change"`, inspect
the generated SQL/operations, and apply it explicitly. `uv run alembic check`
detects metadata drift. Do not use `create_all()` or run migrations automatically
from every API process. Sprint 1's baseline creates no business tables; bootstrap
creates the private schema and Alembic maintains only its version table.

### Checks

In `frontend/`:

```sh
npm ci
npm run lint
npm run format:check
npm run typecheck
npm test
npm run build
```

In `backend/` (unit tests need no database):

```sh
uv sync --locked
uv run ruff check .
uv run ruff format --check .
uv run mypy app
uv run python -m pytest tests/unit -q
```

Integration tests deliberately refuse database names without an `_test` suffix.
Start a separate disposable stack from the repository root; the project name
gives it a separate volume. Its ports must be free:

```sh
POSTGRES_PORT=55432 API_PORT=18000 docker compose -p careermatch-test -f docker-compose.yml -f docker-compose.test.yml up --build --wait
cd backend
export TEST_DB_NAME=careermatch_test
export TEST_DB_PORT=55432
# Enter the application's local password without echoing it or putting it in history.
read -r -s TEST_DB_PASSWORD
export TEST_DB_PASSWORD
uv run python -m pytest tests/integration -q
unset TEST_DB_PASSWORD
```

The tests cover real PostgreSQL transactions, role permissions, migrations,
readiness and unavailable-database behavior. They create and remove a test-only
probe table; no CV fixtures or domain tables are introduced.

For the browser smoke test, run the ordinary Compose stack on API port 8000,
stop any frontend server on port 3000, then run in `frontend/`:

```sh
npm run build
npx playwright install chromium
E2E_EXTERNAL_API=1 npm run test:e2e
```

Playwright starts and stops the production frontend. Without `E2E_EXTERNAL_API=1`,
it also starts and stops a host FastAPI process using the backend environment;
PostgreSQL must already be running. The smoke configuration deliberately uses
ports 3000 and 8000 and does not reuse an unrelated running process.

GitHub Actions runs frontend checks, backend checks with disposable PostgreSQL,
and a Compose/browser smoke job. The latter builds the image, verifies its
non-root user, runs migrations, checks database outage/recovery and recreates the
database container to verify volume persistence. Workflow credentials are public,
disposable CI values, never production secrets. No deployment or external provider
integration is configured.

### Shutdown, configuration and limitations

`docker compose down` stops the development services and preserves the named
volume. **`docker compose down --volumes` permanently deletes that local database**;
use it only for an intentional disposable reset. For the separate test stack,
run `docker compose -p careermatch-test -f docker-compose.yml -f docker-compose.test.yml down --volumes`
from the root when finished. Do not apply test cleanup to another project.

The PostgreSQL bootstrap runs only on an empty volume. Editing passwords in
`.env` does not rotate existing database roles; coordinate a database password
change, or intentionally reset disposable local data. Invalid backend settings
report field names and guidance without their supplied values. CORS origins are
explicit; browser-visible variables must never contain credentials.

The local application role owns its schema so it can run migrations, but has no
superuser, role-creation or database-creation privilege. Separate migration/runtime
grants, production TLS, managed secrets, backups and deployment are future release
work. The current health page does not establish production readiness.

The verified dependency set uses TypeScript 6.0.3 and ESLint 9.39.5 because the
selected Next.js lint configuration constrains their compatible versions. npm
currently marks ESLint 9 deprecated; do not bypass peer checks to upgrade it.
Review the Next.js/tooling upgrade together when a compatible supported combination
is available. Dependency locks pin the complete resolved graph.

See [Sprint 1](docs/Sprint_1.md) for actual verification results and remaining checks.

## Documentation

| Document | Purpose |
| :--- | :--- |
| [Software requirements](docs/SRS.md) | Feature scope, functional requirements and acceptance criteria |
| [System architecture](docs/Architecture.md) | Technology choices, module boundaries and operational design |
| [Architecture diagrams](docs/Architecture_Diagrams.md) | Component relationships and sequence diagrams |
| [Database design](docs/Database_Design.md) | Data models, ownership constraints and relationships |
| [API specification](docs/API_Specification.md) | REST endpoints and planned MCP contracts |
| [AI evaluation](docs/AI_Evaluation.md) | Evaluation methodology, quality metrics and release gates |
| [Release roadmap](docs/Roadmap.md) | MVP milestones and future development |
| [Architecture decisions](docs/adr/001-initial-architecture.md) | Initial architecture rationale |
| [Job-search expansion ADR](docs/adr/002-job-search-workspace.md) | Scope and trade-offs for the planned expansion |
| [Foundation ADR](docs/adr/003-project-foundation.md) | Approved Sprint 1 architecture and trade-offs |
| [Sprint 1](docs/Sprint_1.md) | Foundation task acceptance criteria and verification |

---

<div align="center">

Built by [Ahmed ElShazly](https://github.com/ahmeddshazly)

</div>
