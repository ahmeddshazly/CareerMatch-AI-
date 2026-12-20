# CareerMatch AI — Database design

Version 0.2 | Logical schema proposal | 19 December 2026

## 1. Principles

PostgreSQL is the source of truth for application data. Uploaded binary files are stored in private object storage. UUID primary keys, UTC timestamps, foreign keys, explicit ownership, and immutable input/output snapshots support reproducibility. JSONB is used for structured extraction and analysis details, not as a substitute for core relational relationships.

The identity UUID comes from Supabase Auth; no application password hashes or authentication tokens are stored. Use a private application schema/role; the browser is not granted direct database access.

## 2. ER diagram

```mermaid
erDiagram
  CANDIDATE ||--o{ CV : owns
  CV ||--o{ CV_VERSION : contains
  CV_VERSION ||--o{ ATS_ANALYSIS : analyzed_by
  CANDIDATE ||--o{ JOB : saves
  JOB ||--o{ JOB_REVISION : contains
  JOB_REVISION ||--o{ REQUIREMENT : defines
  CANDIDATE ||--o{ FACT : confirms
  CV_VERSION |o--o{ FACT : may_source
  CV_VERSION ||--o{ MATCH_ANALYSIS : compared
  JOB_REVISION ||--o{ MATCH_ANALYSIS : compared
  MATCH_ANALYSIS ||--o{ MATCH_ITEM : contains
  REQUIREMENT ||--o{ MATCH_ITEM : assessed
  MATCH_ANALYSIS ||--o{ TAILORING : inspires
  CV_VERSION ||--o{ TAILORING : starts_from
  TAILORING ||--o{ SUGGESTION : includes
  CANDIDATE ||--o{ APPLICATION : owns
  JOB_REVISION ||--o{ APPLICATION : targets
  CV_VERSION |o--o{ APPLICATION : submitted_with
  APPLICATION ||--o{ APPLICATION_EVENT : records
```

Optional relationships are identified explicitly in the table definitions below.

## 3. Logical tables

Common columns: id UUID primary key unless stated, owner_id UUID referencing candidate, created_at timestamptz not null. Mutable tables have updated_at. Enforce owner consistency via composite foreign keys or equivalent transactional checks; never rely only on a user-supplied ID.

| Table | Important fields and constraints |
|---|---|
| candidate | id equals identity subject; display_name, locale, created_at. |
| cv | owner_id, label, master_version_id nullable (same cv and owner). |
| cv_version | cv_id, owner_id, parent_version_id nullable, version_number, source_kind (upload/tailored/restore), object_key nullable, media_type, byte_size, sha256, extracted_text nullable, structured_content JSONB nullable, extraction_status, schema_version. Unique (cv_id, version_number). Once finalized, immutable. |
| ats_analysis | cv_version_id, owner_id, status, score nullable, deductions JSONB, rule_version, analysis_schema_version, input_snapshot_hash, provider/model/prompt version nullable, metrics JSONB, error_code nullable, started/finished_at, idempotency_key. |
| job | owner_id, company/title nullable, source_url nullable, current_revision_id nullable, created_at. |
| job_revision | job_id, owner_id, original_text, revision_number, extracted_metadata JSONB, extraction_status, schema_version. Unique (job_id, revision_number). Immutable on finalization. |
| requirement | job_revision_id, owner_id, category, importance (mandatory/preferred/unspecified), text, normalized_key, evidence_offsets JSONB, explicit_years nullable. |
| fact | owner_id, cv_version_id nullable, fact_kind, canonical_text, experience_context (professional/personal/academic/unknown), source_kind (cv/user), evidence JSONB, confirmation_status, confirmed_at nullable, revision, supersedes_fact_id nullable. Corrections create revisions; deletion removes data per retention policy. |
| match_analysis | owner_id, cv_version_id, job_revision_id, fact_snapshot JSONB or immutable fact revision IDs with hash, score nullable, mandatory_gap_count nullable, status, rule_version, model metadata, metrics, error_code, started/finished_at, idempotency_key. |
| match_item | match_analysis_id, requirement_id, owner_id, match_status, evidence_refs JSONB, rationale, score_component. Unique (match_analysis_id, requirement_id). |
| tailoring | owner_id, match_analysis_id, source_cv_version_id, status (draft/reviewed/approved/rejected), confirmed_fact_snapshot_hash, resulting_cv_version_id nullable, model metadata. |
| suggestion | tailoring_id, owner_id, section/path, original_text, proposed_text, fact_refs JSONB, review_state, user_edit nullable. |
| application | owner_id, job_revision_id, submitted_cv_version_id nullable, match_analysis_id nullable, status, applied_at nullable, recruiter details nullable, notes. Submitted CV is explicitly recorded, not silently replaced. |
| application_event | application_id, owner_id, from_status nullable, to_status, occurred_at, optional notes. Append-only. |

CV upload metadata and extracted content can be finalized atomically after parsing; subsequent corrections become a new CV version. Job corrections create new snapshots. Failed analyses never report numeric scores.

## 4. Indexes

Start with owner_id on user-owned tables, (owner_id, created_at), CV/job revision unique indexes, (owner_id, status) for applications, matches on (owner_id, job_revision_id, cv_version_id), and unique owner-scoped idempotency keys per operation. Add additional indexes only after observing query plans. Do not index raw personal content by default.

## 5. Lifecycle and concurrency

- Verify ownership on reads, writes, nested links and downloads.
- Use DB transactions for revisions, new match outputs and application events. Use row locking or a uniqueness constraint with retry when assigning sequence numbers.
- Save analysis metadata before running external calls; record state transition and only mark succeeded when validated outputs are committed.
- If file storage succeeds but metadata write fails, remove the orphan or reconcile later. Never expose a private object key as a public link.
- Finalized CVs, job snapshots and match analyses are read-only except authorized deletion. Submitted applications retain the exact historical CV reference.
- Account deletion must remove or anonymize associated data per agreed policy and clean storage objects; test deletion and failure reconciliation.

## 6. Sprint 1 database scope

Sprint 1 establishes PostgreSQL, a private application schema and non-superuser role, SQLAlchemy engine/session infrastructure, and Alembic with an empty baseline revision. The only persisted table is Alembic's version table. No business models, synthetic CV seeds or business tables are created in this sprint. Schema/role bootstrap is local infrastructure; migrations are explicit commands, not API startup side effects. See ADR-003 and Sprint_1.md.

Sprint 2 introduces candidate, cv and cv_version for authenticated upload and parsing. Sprint 3 introduces ats_analysis with structured extraction and scoring. Sprint 4 introduces jobs, job_revision, requirement, match_analysis and match_item for matching. Subsequent sprints add the remaining tables with their features through reviewed Alembic migrations. All logical table definitions and functional acceptance criteria above remain in force.

Sprint 1 uses real PostgreSQL integration tests for connectivity, session/transaction behavior, role boundaries and migration upgrade/downgrade. Add constraint and ownership tests when owner-scoped tables are introduced. Seed only synthetic CVs in the relevant feature sprints.

## 7. Open decisions

Storage provider, retention interval, full-text-search need, production database host and pricing remain provisional. Add vectors only after evaluating whether retrieval quality requires them.

## 8. Expansion schema (post-MVP; separate migrations)

All tables below follow the existing owner and UTC timestamp conventions. Provider data is kept owner-scoped initially to avoid cross-tenant leakage. No new tables are required in Sprint 1.

| Table | Important fields and constraints |
|---|---|
| search_preference | owner_id, name, filters JSONB (roles, locations, remote, language, salary), enabled. |
| discovery_listing | owner_id, provider, external_id, canonical_url, title, company, location, remote_type nullable, salary_range/currency nullable, language nullable, posted_at nullable, retrieved_at, expires_at nullable, source_payload JSONB only when allowed, normalized_text nullable, duplicate_group_id nullable. Unique (owner_id, provider, external_id) for stable IDs. |
| discovery_job_link | owner_id, listing_id, job_revision_id; unique owner/listing/revision. Explicit save, preserve attribution. |
| listing_observation | owner_id, listing_id, kind (repost/duplicate/expired/user_reported_nonresponse), evidence JSONB, observed_at, rule_version. Observations never assert fraud. |
| listing_preference | owner_id, target_kind (listing/company), normalized_target_key, action (hide/snooze), until_at nullable; unique owner/target. |
| writing_draft | owner_id, job_revision_id, cv_version_id, match_analysis_id nullable, type, status (draft/approved/rejected), current_revision_id nullable. |
| writing_revision | owner_id, draft_id, parent_revision_id nullable, revision_number, body, claim_refs JSONB, fact_snapshot_hash, generation_metadata JSONB, created_at; unique draft/revision_number; immutable after creation. |
| reminder | owner_id, application_id, due_at, status (pending/done/cancelled), completed_at nullable, note, timezone; indexes (owner_id, status, due_at). Snoozing changes due_at; closed application transition cancels pending reminders in same transaction. |
| action_confirmation | owner_id, actor_client_id, action, payload_hash, expires_at, approved_at nullable, consumed_at nullable; approval and consumption verified server-side in one transaction. |
| mcp_tool_event | owner_id, client_id, tool_name, request_id, outcome, duration_ms, confirmation_id nullable; no prompts, CV contents or secrets. |

Application status becomes saved/applied/screening/interviewing/offer/accepted/rejected/withdrawn when analytics is enabled; existing events are retained and mapped explicitly. Rejected, withdrawn and accepted are terminal for reminders. Existing application records add an optional source_listing_id. Application event timestamps and submitted_cv_version_id support cohort analytics. Metrics are derived, not stored as AI estimates; materialized views only after measuring query latency.

### Expansion relationships

```mermaid
erDiagram
  CANDIDATE ||--o{ SEARCH_PREFERENCE : owns
  CANDIDATE ||--o{ DISCOVERY_LISTING : views
  DISCOVERY_LISTING ||--o{ DISCOVERY_JOB_LINK : saved_as
  JOB_REVISION ||--o{ DISCOVERY_JOB_LINK : preserves
  DISCOVERY_LISTING ||--o{ LISTING_OBSERVATION : records
  CANDIDATE ||--o{ LISTING_PREFERENCE : controls
  JOB_REVISION ||--o{ WRITING_DRAFT : targets
  CV_VERSION ||--o{ WRITING_DRAFT : supports
  WRITING_DRAFT ||--o{ WRITING_REVISION : contains
  APPLICATION ||--o{ REMINDER : schedules
  CANDIDATE ||--o{ ACTION_CONFIRMATION : authorizes
  CANDIDATE ||--o{ MCP_TOOL_EVENT : audits
```

Provider listings can change; saved job revisions must not. Preserve observed changes with timestamps. Delete provider caches according to source terms and owner data per retention policy; do not retain raw provider fields unnecessarily. All migrations and constraints require implementation-level approval.
