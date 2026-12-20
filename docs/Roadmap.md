# CareerMatch AI — Release roadmap
Version 0.3 | 19 December 2026 | Planning targets, not delivery commitments.

## Release 1: core job application workflow

| Sprint | Release | Deliverable | Requirements |
|---|---|---|---|
| 1 | Foundation prerequisite for v0.1 | Frontend/backend initialization, modular structure, PostgreSQL/Compose, SQLAlchemy/Alembic, health endpoints, configuration and CI | Infrastructure support for NFR-07, NFR-08, NFR-09, NFR-14; no business features |
| 2 | v0.1 | Authentication and owner-scoped CV upload, validation, text parsing and immutable versions | FR-00, FR-01.01–03; versioning foundations for FR-06 |
| 3 | v0.2 | ATS analyzer: structured extraction, formatting, scoring, persistence, corrections and recommendations | Remaining FR-01 acceptance criteria |
| 4 | v0.3 | Job matching: requirements, evidence, scores and gaps | FR-02 |
| 5 | v0.4 | Candidate knowledge base: discovery, confirmation and retrieval | FR-04 |
| 6 | v0.5 | Tailoring: review, version management and PDF/DOCX export | FR-03, remaining FR-06 acceptance criteria |
| 7 | v1.0 | Application tracker, evaluation, security, observability and deployment | FR-05, all applicable NFRs |

Sprint 1 is foundation-only. The broader v0.1 milestone spans foundation and the subsequent authentication/upload/parser increment. The former 12-week target remains an aspiration, not a fixed sprint duration; re-estimate the calendar after Sprint 1. No functional requirement or acceptance criterion is removed or weakened. SRS.md remains the authoritative requirement inventory. Account deletion, retention and other release gates remain required before public use.

See [Sprint_1.md](Sprint_1.md) for the seven tasks, measurable acceptance criteria and verification commands, and [ADR-003](adr/003-project-foundation.md) for approved decisions.

Prioritize a working analyzer and matcher if time is limited. Do not start the expansion before the core workflows are demonstrably reliable.

## Release 2: AI job-search workspace

| Sequence | Deliverable | Requirements | Release gate |
|---|---|---|---|
| A | Writing assistant and in-app reminders | FR-08, FR-09 | Evidence-validated drafts, private reminders, no automatic sending |
| B | MCP adapter over existing domain services | FR-10 | Authenticated client demo, scope and confirmation tests; discovery tools initially limited to saved jobs |
| C | External job discovery, provider adapters and ranked shortlist | FR-07, FR-10 | Verify provider terms/access, at least one authorized integration, deduplication and partial failure handling |
| D | Application funnel, CV comparison and job quality signals | FR-11 | Correct event-derived metrics, reversible user controls, qualified signals |

Each increment is separately planned after the MVP. Estimate delivery once the prior increment is measured. MCP tools for external discovery and analytics are enabled only when the corresponding domain module is implemented. No new infrastructure is required solely because a feature is planned.

## Definition of done
Acceptance criteria pass, relevant tests pass, code is reviewed, contracts and docs agree, security and failure behaviors are checked, and no known blocking defects remain. Record AI evaluation results and limitations. Each release has a working demo and a reproducible setup.

## Next action
Complete Sprint 1: browser status page → FastAPI readiness → PostgreSQL, with reproducible migrations and CI. Then implement the authenticated CV upload/parser slice in Sprint 2. Keep business modules and post-MVP features out of the foundation scaffold.

## Deferred scope
Automatic job submission/messaging, unrestricted scraping, recruiter tools, interview preparation, learning recommendations, external notifications and autonomous multi-agent execution. Revisit only after explicit scope approval.
