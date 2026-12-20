# CareerMatch AI — API specification

Version 0.2 | Contract-first draft | 19 December 2026

## 1. Conventions

Base path: /api/v1. JSON except multipart uploads and binary exports. Protected endpoints require Authorization: Bearer <access_token>. The authenticated subject determines ownership. Return 404 for nonexistent or other-owner resource IDs to avoid disclosing existence. All dates are ISO 8601 UTC. UUIDs in examples are illustrative.

Use Pydantic response/request models and generated OpenAPI as executable contracts, with stable operation names. Keep paths and schemas aligned with this specification; update docs when decisions change.

For expensive creation endpoints, Idempotency-Key is required. Reuse returns the stored response or current state for the same owner, operation and normalized request; a different payload yields 409. Do not return an existing result to another user.

## 2. Endpoint inventory

| Priority | Method and path | Purpose |
|---|---|---|
| P0 | GET /health | Readiness status (no internal details). |
| P0 | GET /health/live | Liveness independent of PostgreSQL. |
| P0 | GET /me | Verified candidate profile. |
| P0 | POST /cvs | Multipart upload; creates CV and immutable version. |
| P0 | GET /cvs | List owned CVs. |
| P0 | GET /cvs/{cv_id}/versions | List versions. |
| P0 | GET /cv-versions/{version_id} | Read metadata and extracted content. |
| P0 | POST /cv-versions/{version_id}/ats-analyses | Extract + score a version. |
| P0 | GET /ats-analyses/{analysis_id} | Latest persisted status/results for one analysis. |
| P1 | POST /jobs | Save job text, classify requirements and create snapshot. |
| P1 | GET /jobs/{job_id} | Read job/current revision. |
| P1 | POST /jobs/{job_id}/revisions | Save revised job text and requirements. |
| P1 | POST /matches | Analyze CV version against job revision and confirmed facts. |
| P1 | GET /matches/{match_id} | Read score, evidence and mandatory gaps. |
| P2 | GET /facts | List candidate knowledge. |
| P2 | POST /facts | Confirm or add candidate fact. |
| P2 | PATCH /facts/{fact_id} | Correct via new revision. |
| P2 | DELETE /facts/{fact_id} | Remove fact and apply retention rules. |
| P3 | POST /tailorings | Generate proposals referencing facts. |
| P3 | PATCH /tailorings/{id}/suggestions/{suggestion_id} | Accept/reject/edit proposal. |
| P3 | POST /tailorings/{id}/approve | Validate approved claims; create new CV version. |
| P3 | GET /cv-versions/{id}/export?format=pdf | Download approved CV (pdf or docx). |
| P4 | GET /applications | List/filter applications. |
| P4 | POST /applications | Create application referencing exact job and CV version. |
| P4 | PATCH /applications/{id} | Change status and record event. |
| P4 | DELETE /applications/{id} | Delete record per policy. |
| P4 | GET /applications/{id}/events | Status history. |

Identity registration, login and password-reset flows use managed Supabase Auth; these are not duplicate API endpoints. Implement user deletion/export before real public use.

### Sprint 1 operational contract

Only `GET /api/v1/health` and `GET /api/v1/health/live` are implemented in Sprint 1. Both are public and return HTTP 200 with `{"status":"ok"}` on success. Liveness does not query the database. Readiness runs a bounded `SELECT 1`; database failure or timeout returns HTTP 503 with `{"error":{"code":"DATABASE_UNAVAILABLE","message":"Service temporarily unavailable. Please retry.","request_id":"<server-generated UUID>","retryable":true}}`. Responses include `X-Request-ID` and `Cache-Control: no-store`. Neither endpoint exposes connection details or exception messages. Readiness confirms connectivity, not migration currency; migration checks are separate release steps. All business endpoint contracts remain planned for subsequent sprints.

## 3. Upload contract

POST /api/v1/cvs, multipart fields file and optional label. Provisional limit 10 MiB. PDF and DOCX accepted; reject invalid signatures, malformed files, oversized content and unsupported scanned PDFs. The upload step may create an unparsed version; text extraction is finalized in the analysis step.

201 example:
```json
{
  "cv_id": "00000000-0000-4000-8000-000000000001",
  "version_id": "00000000-0000-4000-8000-000000000002",
  "version": 1,
  "filename": "synthetic-cv.pdf",
  "media_type": "application/pdf",
  "extraction_status": "pending"
}
```

## 4. ATS analysis contract

POST /api/v1/cv-versions/{version_id}/ats-analyses with an Idempotency-Key. The first implementation runs synchronously with a bounded timeout. 201 indicates a created successful analysis; failures return a consistent error including the persisted analysis ID if available. A future durable worker may return 202 and Location without changing the result schema.

GET /api/v1/ats-analyses/{analysis_id} response example:
```json
{
  "id": "00000000-0000-4000-8000-000000000003",
  "status": "succeeded",
  "score": 82,
  "score_type": "heuristic_ats_compatibility",
  "rule_version": "ats-v0.1",
  "components": {"parseability": 90, "formatting": 80, "sections": 80, "content_quality": 70},
  "deductions": [
    {"rule_id": "ATS-FMT-01", "reason": "Potential multi-column reading-order issue", "evidence": "page 1", "recommendation": "Review text extraction order"}
  ],
  "disclaimer": "This estimate does not reproduce an employer's ATS ranking."
}
```
All examples use synthetic data; the displayed total equals the proposed weighted component score rounded once (81.5 to 82). Production values must be computed from the implemented rule version. Failed or pending records use score: null.

## 5. Job matching contract

POST /api/v1/jobs:
```json
{"title":"Applied AI Engineer","company":"Example Co","description":"Build production Python services. Kubernetes is preferred."}
```

POST /api/v1/matches:
```json
{
  "cv_version_id": "00000000-0000-4000-8000-000000000002",
  "job_revision_id": "00000000-0000-4000-8000-000000000004"
}
```

GET /api/v1/matches/{match_id}:
```json
{
  "id": "00000000-0000-4000-8000-000000000005",
  "status": "succeeded",
  "score": 80,
  "rule_version": "match-v0.1",
  "mandatory_gap_count": 0,
  "requirements": [
    {
      "requirement_id": "00000000-0000-4000-8000-000000000006",
      "importance": "mandatory",
      "text": "Python services",
      "status": "matched",
      "evidence": [{"source_type":"cv_version","section":"Experience","quote":"Built Python APIs"}]
    },
    {
      "requirement_id": "00000000-0000-4000-8000-000000000007",
      "importance": "preferred",
      "text": "Kubernetes",
      "status": "needs_confirmation",
      "evidence": []
    }
  ]
}
```

Allowed statuses: matched, partially_matched, not_evidenced, needs_confirmation, confirmed_gap. No positive match without validated evidence. Uncertainty is not a confirmed gap. Mandatory unknowns/gaps are separately surfaced.

## 6. Fact and tailoring contracts

POST /facts accepts fact_kind, text, experience_context, optional cv_version_id/evidence, and explicit confirmation. The server records source and confirmation timestamp. AI-suggested facts start unconfirmed; they cannot be used as approved claims.

A tailoring proposal contains source_cv_version_id, match_id, suggestions with original/proposed text, evidence fact IDs, and review state. Approve only after individual review, validation of evidence and final user approval. Approval creates a new revision and never changes the source CV.

## 7. Error model

```json
{
  "error": {
    "code": "UNSUPPORTED_DOCUMENT",
    "message": "Scanned PDFs are not supported in this release.",
    "request_id": "example-request",
    "retryable": false
  }
}
```

| HTTP status | Meaning |
|---|---|
| 400 | Malformed request |
| 401 | Missing/invalid token |
| 404 | Resource unavailable or not owned |
| 409 | Idempotency conflict or invalid state transition |
| 413 | File larger than supported limit |
| 415 | Unsupported document type |
| 422 | Input or extraction validation error |
| 429 | Rate limited; respect Retry-After |
| 502/503 | Provider or temporary dependency failure |
| 504 | Analysis exceeded time budget |
| 500 | Unexpected internal error; sanitized message |

Never include stack traces, full CV text, provider credentials or private storage paths in public errors.

## 8. Acceptance and verification

Contract tests must cover valid requests, malformed inputs, ownership, timeout/retry behavior, state transitions and persisted outputs. Mock external model calls in deterministic unit tests; evaluate actual LLM behavior separately against synthetic datasets. Verify that every ID in a response references the exact stored input version.

## 9. Expansion endpoint inventory (post-MVP)

Same base path, owner scope, validation, error model and versioning conventions. The following contracts are proposed, not implemented.

| Phase | Method and path | Purpose |
|---|---|---|
| A | POST /writing-drafts | Generate an unapproved draft from job revision and CV version, type, preferences and optional screening question; idempotent |
| A | GET /writing-drafts/{id} | Read draft and revision history |
| A | POST /writing-drafts/{id}/revisions | Save a user-edited or regenerated revision; validate evidence |
| A | POST /writing-drafts/{id}/approve | Approve exact reviewed revision and claim references |
| A | GET /reminders?status=pending | List due/upcoming reminders |
| A | POST /applications/{id}/reminders | Create reminder from UTC due_at plus display timezone |
| A | PATCH /reminders/{id} | Snooze, complete or cancel |
| B | POST /action-confirmations | Request a short-lived pending confirmation for an allowlisted action and exact payload |
| B | POST /action-confirmations/{id}/approve | Approve from authenticated, trusted first-party UI |
| C | GET /search-preferences | Read saved filters |
| C | POST /search-preferences | Create filters |
| C | PATCH /search-preferences/{id} | Edit filters |
| C | POST /discovery/search | Search permitted providers; bounded fan-out; idempotent |
| C | GET /discovery/listings | Paginated normalized results and filters |
| C | POST /discovery/listings/{id}/save | Create or reuse owned job revision from external listing; idempotent |
| D | GET /analytics/funnel | Date-cohort metrics with counts and denominators |
| D | GET /analytics/cv-comparison | Exact submitted CV-version cohorts and sample sizes |
| D | GET /discovery/listings/{id}/observations | Timestamped listing observations and source evidence |
| D | PUT /listing-preferences/{target_kind}/{target_key} | Hide or snooze a listing/company |
| D | DELETE /listing-preferences/{target_kind}/{target_key} | Remove user preference |

Discovery search accepts filters, provider allowlist and page cursor. Response includes normalized listings, per-provider status (success/partial/failed), fetched_at, next cursor and warnings. Return usable partial results when one source fails; 503 if none is available and no clearly labeled cached data can be served. Salary/date/language may be null. Explicit save is required before calling POST /matches with the resulting job_revision_id.

Writing responses include draft_id, revision_id, body, status, claim_refs and unresolved_questions. Approved exports use only the reviewed revision. Reminders use UTC instants and user's display timezone; no outbound delivery is promised.

Analytics uses applied-at cohort [from,to) in UTC with optional role/source filters, current as-of timestamp, metric_version, distinct application counts and denominators. For response rate, count applications with a recorded screening/interview/offer/accepted/rejected event after applying divided by all applied in cohort. Interview conversion counts applications reaching interviewing, divided by applied. Without recorded events, no assumption of response. Zero denominators are null. Show cohort size and missing historical data. CV comparisons group by actual submitted CV version and are descriptive only. Added stages screening/accepted/withdrawn are explicitly mapped from existing status data; do not invent historical events.

## 10. MCP tool contracts (FR-10)

MCP transport and authentication configuration are design-review items; tools call the same service methods as REST endpoints. Every tool uses strict typed inputs and owner-scoped output. Tools are advertised only if feature is enabled and authorized. No tool may send emails or submit external applications.

| Tool | Scope / behavior |
|---|---|
| list_saved_jobs | Read owned job snapshots; pagination |
| get_candidate_facts | Read selected relevant evidence; minimize sensitive fields |
| get_ats_analysis | Read persisted ATS analysis by ID |
| get_match_analysis | Read persisted match and gaps by ID |
| list_applications | Read application summaries and filter |
| list_due_reminders | Read due reminders (phase A dependency) |
| analyze_cv | Generate bounded analysis using existing service; explicit delegated analysis scope and idempotency |
| match_job | Generate matching analysis from owned snapshots; explicit delegated analysis scope and idempotency |
| propose_tailoring | Create unapproved proposal; delegated draft scope and idempotency |
| draft_application_message | Create unapproved writing draft; delegated draft scope and idempotency |
| request_action_confirmation | Request pending confirmation for allowlisted action and payload |
| save_discovered_job | Phase C only; consume valid confirmation |
| update_application_status | Consume valid confirmation; append event atomically |
| search_jobs | Saved jobs in phase B; external discovery only after phase C is enabled and permitted |
| get_application_analytics | Phase D only; read metric summaries |

For mutations, the confirmation token is tied to identity, client, action and canonical payload hash; expiry, mismatching payload or replay is rejected. Approval is obtained outside the agent through the trusted UI. Scope checks precede any execution; confirmed mutation is idempotent and audit-logged. No raw bearer tokens in tool results. Tool errors expose stable codes, not confidential internal state.
