# ADR-001 — Initial architecture and technology stack

- Date: 17 December 2026
- Status: Accepted as initial direction; implementation details subject to review
- Decision owner: Project maintainer

## Context

CareerMatch AI needs CV upload and parsing, deterministic scoring, LLM-assisted structured extraction, matching, candidate fact provenance, versioned tailoring and application tracking. It is an initial solo-engineer project that should be demonstrable early while maintaining security, predictable behavior and testability. Infrastructure complexity must be proportionate to actual workload.

## Decision

Use a Next.js/TypeScript frontend and a Python/FastAPI modular monolith, supported by PostgreSQL, SQLAlchemy, Alembic, Pydantic, managed Supabase Auth and a private storage adapter. Use OpenAI first behind an LLM provider interface, Docker for development/deployment, GitHub Actions for CI and Vercel for frontend hosting; the container hosting provider is not decided.

Score calculations are deterministic and versioned. AI output is constrained by typed schemas and validated against source evidence; human review is mandatory for tailoring. Begin with synchronous bounded analysis and persisted state; defer durable worker and broker until measurements justify them.

## Alternatives considered

| Alternative | Advantages | Why not initially |
|---|---|---|
| React + Vite | Lightweight SPA, simpler client-only tooling | Next.js is a reasonable portfolio fit and supports dashboards plus public pages. Revisit if complexity grows. |
| NestJS backend | One language, strong conventions, established Node skills | Python strengthens AI/document-processing experience and allows direct access to relevant libraries. |
| Microservices | Independent scaling and deployment | Distributed failure modes, coordination and deployment overhead before a meaningful need. |
| Custom authentication | Full control | High security/maintenance cost for non-differentiating functionality. |
| MongoDB | Flexible JSON model | Relationships, revisions and transactional integrity favor PostgreSQL; JSONB handles flexible structures. |
| Multiple LLM providers immediately | Redundancy/comparison | More evaluation and integration cost than needed to validate MVP. |
| Redis/Celery, Kubernetes from day one | Durable processing and orchestration possibilities | Adds infrastructure and operational work before demand is measured. |

## Consequences

Positive: relatively small deployment surface, clear authority boundaries, reproducible scores, testability and incremental development. Trade-offs: separate frontend/backend runtimes, managed identity dependency, limited synchronous analysis capacity and potential provider lock-in mitigated by adapters.

## Revisit when

- Latency/timeout failures or queueing demand exceed synchronous limits.
- Evaluation demonstrates that retrieval or provider selection materially affects quality.
- Independent scaling or deployment boundaries become necessary.
- Cost, security or reliability measurements disagree with our initial approach.
- A new architecture decision affects public contracts, persistence or authentication.

Record follow-up decisions as new ADRs rather than editing accepted historical rationale silently.
