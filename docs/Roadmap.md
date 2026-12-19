# CareerMatch AI — Release roadmap
Version 0.2 | 19 December 2026 | Planning targets, not delivery commitments.

## Release 1: core job application workflow (unchanged 12-week target)

| Weeks | Release | Deliverable | Requirements |
|---|---|---|---|
| 1–2 | v0.1 | Foundation: authentication, project setup, PostgreSQL, upload and parsing | FR-00, FR-01 |
| 3–4 | v0.2 | ATS analyzer: extraction, formatting, scoring, recommendations | FR-01 |
| 5–6 | v0.3 | Job matching: requirements, evidence, scores and gaps | FR-02 |
| 7–8 | v0.4 | Candidate knowledge base: discovery, confirmation and retrieval | FR-04 |
| 9–10 | v0.5 | Tailoring: review, version management and PDF/DOCX export | FR-03, FR-06 |
| 11–12 | v1.0 | Application tracker, evaluation, security, observability and deployment | FR-05, NFRs |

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
Continue Sprint 1: smallest working CV upload/parser vertical slice. Keep the new features in the backlog, not the initial scaffold.

## Deferred scope
Automatic job submission/messaging, unrestricted scraping, recruiter tools, interview preparation, learning recommendations, external notifications and autonomous multi-agent execution. Revisit only after explicit scope approval.
