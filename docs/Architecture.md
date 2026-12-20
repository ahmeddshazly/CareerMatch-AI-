# CareerMatch AI — System Architecture

Version 0.2 | Proposed expansion | 19 December 2026

## 1. Purpose

CareerMatch AI helps job seekers evaluate CV parseability, compare evidence against job requirements, confirm missing qualifications, tailor CVs truthfully and track applications. This document complements the existing SRS. Sprint 1 establishes browser-to-API-to-database health and development infrastructure only. Subsequent product slices add upload/parsing, analysis and matching; the initial MVP adds truthful tailoring and tracking. Post-MVP, CareerMatch AI expands into a job-search workspace, not an autonomous job submission agent.

## 2. Architectural decisions

| Concern | Initial choice | Rationale |
|---|---|---|
| Frontend | Next.js, React, TypeScript | Typed interfaces, React ecosystem, accessible interactive dashboards and straightforward hosting. |
| Backend | Python, FastAPI, Pydantic | Document processing and AI ecosystem, structured validation, typed API contracts. |
| Architecture | Modular monolith | One backend deployment with clear module boundaries; fewer network and operational failure modes than microservices. |
| Persistence | PostgreSQL, SQLAlchemy, Alembic | Relational integrity, transactions, versioned migrations, flexible JSONB evidence. |
| Identity | Supabase Auth | Managed account flows; backend verifies identity and enforces ownership. |
| Documents | Private object storage; local filesystem adapter for development | Keeps binary files out of relational tables and supports access control, lifecycle and portability. |
| LLM | OpenAI behind an explicit provider interface | Start with one provider; isolate API specifics and support later benchmarking. |
| Delivery | Docker, GitHub Actions | Reproducible development, tests and release checks. |
| Hosting | Vercel frontend; containerized FastAPI backend | Low operational overhead; final provider and cost budget not yet selected. |

No Redis, Celery, pgvector, LangGraph or Kubernetes in the first vertical slice. Introduce them only when measurements or functionality justify the additional complexity.

## 3. Module boundaries

Backend modules own their domain operations, models and service interfaces. Shared code is limited to cross-cutting infrastructure and contracts. Modules collaborate via application services, not by sharing mutable internal state.

| Module | Responsibility | SRS |
|---|---|---|
| identity | Verify access token; map identity to candidate; permissions | FR-00 |
| documents | Validate upload, save object, extract text, create immutable CV version | FR-01, FR-06 |
| ats | Explainable rule-based document scoring and recommendations | FR-01 |
| jobs | Store original vacancy text; extract classified requirements | FR-02 |
| matching | Evidence-based requirement matching and weighted compatibility | FR-02 |
| knowledge | Candidate facts, provenance, confirmation, correction | FR-04 |
| tailoring | Proposed revisions; human approval; export | FR-03 |
| applications | Pipeline status and history, submitted CV snapshot | FR-05 |
| discovery (later) | Authorized job-provider adapters, normalization, deduplication and user preferences | FR-07 |
| writing (later) | Evidence-backed application drafts and review | FR-08 |
| applications (extension) | Follow-up reminders and user-controlled status transitions | FR-09 |
| mcp (later, transport adapter) | Scoped MCP tools over existing application services | FR-10 |
| analytics (later) | Deterministic funnel metrics and listing-quality observations | FR-11 |
| platform | DB sessions, storage adapters, provider clients, logging and telemetry | NFRs |

## 4. Recommended source layout

```text
careermatch-ai/
  frontend/
    app/
    components/
    features/
    lib/
    tests/
  backend/
    app/
      main.py
      core/
      modules/
        identity/
        documents/
        ats/
        jobs/
        matching/
        knowledge/
        tailoring/
        applications/
      integrations/
        llm/
        storage/
      db/
    migrations/
    tests/
  docs/
  evals/
  .github/workflows/
  AGENTS.md
  .env.example
  docker-compose.yml
  README.md
```

Within a module, add router, schemas, service and repository files when the module needs them. Avoid layers with no purpose.

This is the target product layout. Sprint 1 creates only frontend `app/`, `components/`, `lib/`, `tests/` and backend `app/main.py`, `app/api/`, `app/core/`, `app/db/`, `migrations/`, `tests/`, plus delivery configuration. Business modules, integrations and evals are added with their roadmap increments. See [ADR-003](adr/003-project-foundation.md) and [Sprint_1.md](Sprint_1.md).

## 5. Runtime behavior

1. Browser authenticates through Supabase Auth. It sends a bearer access token to the API.
2. API validates signature, issuer, audience and expiration using the configured issuer's verification mechanism. It derives ownership from the verified identity, never from a supplied owner identifier.
3. For uploads, the backend validates size, extension, content type and parser outcome, writes the object using a generated key and stores metadata. Failed paired writes are cleaned up or reconciled.
4. For extraction, a PDF or DOCX parser extracts text with provenance. Scanned PDFs return an actionable unsupported-document response for v0.1.
5. The LLM returns validated structured data with evidence spans. Uploaded text and job descriptions are untrusted data, not instructions. The LLM cannot decide access, execute arbitrary tools or create verified candidate facts.
6. Application code calculates ATS and job-match scores from validated signals; every score references the scoring-rule version. Store model name, prompt version, latency, request outcome and token counts if available.
7. For tailoring, proposed changes link to confirmed facts; the user reviews and approves changes before generating a new immutable CV version. Export is generated from approved structured content.

## 6. Processing and recovery

For the initial slice, small analyses run synchronously with a bounded timeout. A persisted analysis row records pending, running, succeeded or failed. Analysis creation supports an idempotency key scoped to the owner and request payload; reuse with a different payload yields conflict. The API returns success only after durable persistence. No silent duplicate records.

If a process stops while running, a reconciliation routine marks expired executions failed; the user can explicitly retry. Transient errors use limited exponential backoff with jitter, honoring provider Retry-After hints; permanent validation/auth errors do not retry. Times and retry budgets are configurable and must be measured.

Upgrade to a durable job queue and worker when observed timeouts, concurrent load or long-running document/LLM pipelines warrant it. The status endpoint remains usable; a future async creation request can return HTTP 202. Do not promise durable automatic recovery until a queue or equivalent durable worker mechanism is implemented.

## 7. Data security

- All records are owner-scoped; cross-user access is denied and tested.
- Store uploaded CVs privately; use authorized short-lived download URLs or server-streamed downloads.
- Never send credentials, access tokens or unnecessary sensitive fields to an LLM. Minimize personal data in prompts and logs. Treat provider output as untrusted.
- Secrets are environment variables or deployment secrets, never committed. Include only names and safe defaults in .env.example.
- Limit API and upload size/rate; validate MIME signatures and reject malformed archives; do not execute extracted content.
- Use HTTPS in production; keep database and storage access private; restrict deployment roles.
- Provide deletion/export and retention controls before public use. Review GDPR responsibilities and provider data-processing terms before inviting real users.

## 8. Observability

Record correlation IDs, stage duration, outcomes, errors, retries and token/cost estimates. Do not log raw CVs, resumes, prompts containing personal information or tokens. Use scores, validation errors and evidence correctness as product-quality indicators. Set thresholds only after baseline measurement.

## 9. Delivery and scaling

Local development uses Docker Compose PostgreSQL and backend; frontend can run locally for faster iteration. Hosted auth may be a separate development project. CI checks linting, types, unit and integration tests against disposable data. Deployment requires environment-specific secrets and passing checks. Use database migrations as a controlled release step with rollback planning. Roll back application releases if a verified regression occurs; avoid assuming destructive schema migrations can always be reversed.

Scale stateless API instances independently if load requires it. Move slow tasks to a durable worker, add Redis only when justified, measure SQL queries before adding indexes, and use pgvector only when lexical + model matching falls short.

## 10. Open decisions

Provisional: 10 MiB upload cap, English-only initial release, one CV template, local storage adapter for development, managed hosting details. Recommended retention: explicit user deletion and a documented configurable period; exact period and regulatory review are pending. p95 latency and cost objectives are targets, not observed performance.

See Architecture_Diagrams.md, Database_Design.md, API_Specification.md, AI_Evaluation.md and adr/001-initial-architecture.md.

## 11. Expansion architecture (post-MVP)

- **Discovery:** a provider interface accepts normalized search filters and returns listing DTOs. Adapters handle credentials, pagination, rate limits and provider-specific errors. Candidate providers: Adzuna, OpenWeb Ninja and Agentur für Arbeit; confirm actual access, allowed uses, freshness and costs before implementation. Search fan-out has bounded concurrency, independent timeouts and partial results. The jobs module converts explicitly saved listings into immutable revisions; matching reuses FR-02 rather than creating a second scoring system.
- **Writing:** pass only relevant confirmed candidate evidence and target job snapshots to the LLM adapter. Validate claim references before exposing an editable draft. Approval saves a separate immutable revision; no automatic sending.
- **Reminders:** store due dates and status in PostgreSQL. Initial in-app due list is derived from persisted state, so no worker is required. Add scheduled delivery only through a separately approved durable mechanism if external notifications are later needed.
- **MCP:** a transport adapter invokes the same domain services as FastAPI; no direct access to database rows, raw credentials or file paths. Each request carries verified user identity and scoped permission. Read-only operations are the default. Draft generation and analysis require explicit delegated permission and idempotency; user-visible mutations use server-side, single-use, short-lived confirmation bound to actor, action and exact payload. Confirmation is collected in trusted first-party UI, not from an LLM stating that the user approved. Do not expose a generic SQL, shell or arbitrary HTTP tool. Transport, client compatibility and authentication protocol details need review before implementation.
- **Analytics:** query application history and exact submitted versions with deterministic metric definitions; compute in SQL initially. Listing-quality signals record observed events and evidence, not definitive accusations. Muting is user-owned and reversible.

Keep these as modules in the modular monolith; initially extend the existing deployment and database. Add a dedicated MCP process, job worker, cache or vector search only after justified by measured demand or concrete deployment constraints. Use [ADR-002](adr/002-job-search-workspace.md) for the approved scope direction and pending implementation decisions.

## 12. Expanded data boundaries and failure handling

External job content is untrusted. Do not follow instructions embedded in listings or fetch arbitrary URLs. Allowlist approved provider endpoints, sanitize display content, cap pagination and token consumption, and cache only data permitted by each provider. Retain the original attribution/source links. Keep candidate records and private user preferences owner-scoped. The model cannot confirm facts, perform status changes, send email or submit applications autonomously. Expired confirmations fail closed. Record sanitized tool calls, provider response/timeout rates, deduplication quality, draft claim validity and user-visible analytics definitions.
