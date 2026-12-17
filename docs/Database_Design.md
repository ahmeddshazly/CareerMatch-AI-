# CareerMatch AI — Database design

Version 0.1 | Logical schema proposal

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

Implement candidate, cv, cv_version, and ats_analysis only, with minimal columns required for upload, parsing and status. Add jobs, job_revision, requirement, match_analysis and match_item when job matching begins. Add the remaining tables through reviewed Alembic migrations rather than building unused schema now.

Use PostgreSQL integration tests (not only SQLite) for constraints, ownership and transaction behavior. Seed only synthetic CVs.

## 7. Open decisions

Storage provider, retention interval, full-text-search need, production database host and pricing remain provisional. Add vectors only after evaluating whether retrieval quality requires them.
