# CareerMatch AI — Software Requirements Specification
Version 0.1 | Draft | 3 December 2026

## 1. Purpose and scope
CareerMatch AI helps individual job seekers analyze CV compatibility, match job descriptions, discover undocumented qualifications, tailor CVs and track applications. Recruiter tools, learning recommendations, interview coaching and application analytics are deferred. The first release prioritizes parsing and matching; the MVP includes all seven modules below.

## 2. Functional requirements and acceptance criteria
Acceptance criteria are observable conditions that must be satisfied for a feature to be accepted. They provide a basis for automated tests. Requirement IDs are stable identifiers.

### FR-00 — Authentication and user management
**User story:** As a job seeker, I want a private account so I can securely manage career data.

| ID | Requirement | Acceptance criterion |
|---|---|---|
| FR-00.01 | Registration | Valid credentials create an account; duplicate accounts are handled safely. |
| FR-00.02 | Login/logout | Valid credentials establish a session; logout invalidates it. |
| FR-00.03 | Password reset | A valid reset token permits password change; expired tokens fail. |
| FR-00.04 | Profile management | Users can view and update their own profile. |
| FR-00.05 | Account deletion | Associated personal data is deleted according to the retention policy. |
| FR-00.06 | Session and access control | Unauthenticated requests and cross-user resource access are denied. |

### FR-01 — CV parsing and ATS compatibility
**User story:** As a job seeker, I want to upload a CV and identify compatibility problems before applying.

| ID | Requirement | Acceptance criterion |
|---|---|---|
| FR-01.01 | PDF/DOCX upload | Valid supported documents are accepted and associated with their owner. |
| FR-01.02 | Validation | Unsupported, oversized or corrupt documents return actionable errors. Size limit TBD. |
| FR-01.03 | Text extraction | Readable document text is extracted; failures are reported. |
| FR-01.04 | Structured extraction | Contact details, experience, skills, education and certifications conform to a defined schema; absent data is not invented. |
| FR-01.05 | Section analysis | Missing relevant sections are identified. |
| FR-01.06 | Formatting analysis | Detectable layout and parsing issues are explained with evidence. |
| FR-01.07 | Content quality | Weak or unclear bullets receive actionable feedback without inventing metrics. |
| FR-01.08 | ATS score | Score is 0–100; identical normalized inputs and rule versions produce identical scores. |
| FR-01.09 | Recommendations | Each deduction has an explanation and suggested action. |
| FR-01.10 | Persistence | Owner can retrieve saved analysis linked to the analyzed CV version. |
| FR-01.11 | Correction | User can correct extracted data and request reanalysis. |

### FR-02 — Job description matching
**User story:** As a job seeker, I want to compare my CV with a vacancy to understand fit and gaps.

| ID | Requirement | Acceptance criterion |
|---|---|---|
| FR-02.01 | Job description input | Pasted text is accepted; empty input is rejected. |
| FR-02.02 | Job metadata | Company and title are extracted when present. |
| FR-02.03 | Mandatory requirements | Explicit must-haves are classified separately. |
| FR-02.04 | Preferred requirements | Nice-to-haves are distinguished from mandatory items. |
| FR-02.05 | Skills extraction | Technical and soft skills retain source evidence. |
| FR-02.06 | Seniority extraction | Experience duration and seniority requirements are captured when stated. |
| FR-02.07 | Exact matching | Normalized equivalent keywords can match. |
| FR-02.08 | Semantic matching | Related experience can be matched with supporting evidence. |
| FR-02.09 | Gap analysis | Partial, absent and uncertain evidence is distinguished from confirmed gaps. |
| FR-02.10 | Evidence | Every positive match links to supporting CV text. |
| FR-02.11 | Compatibility score | Score is 0–100; mandatory gaps remain visible independently. |
| FR-02.12 | Recommendations | Gaps generate actionable suggestions; updated profiles can be reanalyzed. |

Match statuses: matched, partially matched, not evidenced, needs confirmation, confirmed gap. Absence from a CV does not establish absence of experience.

### FR-03 — AI-powered CV tailoring
**User story:** As a job seeker, I want relevant CV improvements without fabricated experience.

| ID | Requirement | Acceptance criterion |
|---|---|---|
| FR-03.01 | Rewrite bullets | Proposed claims are traceable to existing or confirmed experience. |
| FR-03.02 | Headline | Suggest a relevant headline without misrepresenting employment titles. |
| FR-03.03 | Reorder achievements | Relevant achievements can be prioritized. |
| FR-03.04 | Skills suggestions | Suggested skills are supported by candidate evidence. |
| FR-03.05 | Removal suggestions | User can review proposed omissions. |
| FR-03.06 | Additional qualifications | Only confirmed facts may be incorporated as claims. |
| FR-03.07 | Comparison | Original and proposed content can be compared. |
| FR-03.08 | Human approval | User can accept, reject or edit individual suggestions. |
| FR-03.09 | Rescoring | Tailored version can be analyzed under the same scoring rules. |
| FR-03.10 | Export | Approved content exports to readable PDF and DOCX; original remains unchanged. |

### FR-04 — Candidate knowledge base
**User story:** As a job seeker, I want to reuse my complete professional experience across applications.

| ID | Requirement | Acceptance criterion |
|---|---|---|
| FR-04.01 | Structured profile | Candidate facts persist per user. |
| FR-04.02 | CV import | Extracted facts retain CV provenance. |
| FR-04.03 | Manual achievements | User can add experience and supporting details. |
| FR-04.04 | Clarification | Missing evidence prompts relevant questions; answered questions are not unnecessarily repeated. |
| FR-04.05 | Experience classification | Professional, personal and academic experience remain distinct. |
| FR-04.06 | Project association | Qualifications can be linked to projects or employment. |
| FR-04.07 | Confirmation | User-confirmed facts persist with confirmation status. |
| FR-04.08 | Retrieval | Relevant confirmed facts are available to tailoring; unconfirmed facts cannot become claims. |
| FR-04.09 | Editing/deletion | Users can correct or remove stored qualifications. |
| FR-04.10 | Provenance | Each fact records its source. |

### FR-05 — Application tracker
**User story:** As a job seeker, I want to manage applications and follow-ups centrally.

| ID | Requirement | Acceptance criterion |
|---|---|---|
| FR-05.01 | Application CRUD | Owner can create, view, update and delete applications. |
| FR-05.02 | Job metadata | Company, title and URL can be stored. |
| FR-05.03 | Job description | Historical job text remains available. |
| FR-05.04 | CV association | Application references the exact submitted CV version. |
| FR-05.05 | Analysis association | Application can reference matching analysis. |
| FR-05.06 | Status | User can update saved/applied/interviewing/offer/rejected status. |
| FR-05.07 | Dates | Application dates are stored and retrievable. |
| FR-05.08 | Recruiter details | Owner can record recruiter contact information. |
| FR-05.09 | Interviews | Interview dates and notes can be recorded. |
| FR-05.10 | Feedback | Rejection feedback can be stored. |
| FR-05.11 | Search/filter | Filter by company, status, date and compatibility. |
| FR-05.12 | History | Status changes retain timestamps. |

### FR-06 — CV version management
**User story:** As a job seeker, I want to preserve and compare CV versions.

| ID | Requirement | Acceptance criterion |
|---|---|---|
| FR-06.01 | Master CV | A master version can be designated. |
| FR-06.02 | Tailored versions | Creating a tailored version does not overwrite its parent. |
| FR-06.03 | Job association | Versions can reference target vacancies. |
| FR-06.04 | Metadata | Creation timestamps are retained. |
| FR-06.05 | Comparison | Differences between versions can be inspected. |
| FR-06.06 | Restore | Previous content can be restored as a new revision. |
| FR-06.07 | Export | Individual versions can be exported. |
| FR-06.08 | Scores | Analyses reference the exact version and scoring rules. |
| FR-06.09 | Submitted snapshots | Submitted CV versions cannot be silently modified. |

## 3. Scoring requirements
Two independent scores; neither represents an employer's actual ATS ranking. Proposed ATS weights: parseability 35%, formatting 25%, section completeness 20%, content quality 20%. Proposed job match weights: mandatory technical skills 35%, relevant experience 25%, semantic responsibility alignment 20%, preferred qualifications 10%, seniority 5%, education/certifications 5%. Backend calculates weighted scores deterministically from validated inputs; normalize applicable weights, prevent double counting, flag mandatory gaps independently. Weights require evaluation before release.

## 4. Non-functional requirements
| ID | Category | Proposed requirement |
|---|---|---|
| NFR-01 | Security | Authentication and resource-level authorization. |
| NFR-02 | Privacy | Encryption in transit and at rest. |
| NFR-03 | Performance | Non-AI API p95 under 500 ms at defined load (load TBD). |
| NFR-04 | AI latency | Standard CV analysis target within 30 seconds. |
| NFR-05 | Reliability | Retry transient failures without duplicate records. |
| NFR-06 | Scalability | Concurrent analysis requests; capacity target TBD. |
| NFR-07 | Maintainability | Modular architecture and clear responsibilities. |
| NFR-08 | Testing | Target 80% coverage of core business logic. |
| NFR-09 | Observability | Structured logs, metrics and error tracking; avoid logging sensitive CV data. |
| NFR-10 | Cost | Track token usage and estimated cost per analysis. |
| NFR-11 | Explainability | Traceable evidence for matching decisions. |
| NFR-12 | Integrity | Versioned CVs and reproducible scores. |
| NFR-13 | AI safety | Treat uploaded content as untrusted data. |
| NFR-14 | Accessibility | Responsive and keyboard-accessible interface. |
| NFR-15 | Data protection | Data export, retention and deletion controls; GDPR compliance assessment pending. |

## 5. AI evaluation
Create a labeled CV/job dataset. Measure extraction accuracy, requirement classification, matching precision/recall, unsupported claims, evidence accuracy, schema compliance, latency and cost. Acceptance thresholds remain TBD; no measured results yet.

## 6. Open product decisions
Proposed defaults, not approved: multi-user SaaS; pasted job descriptions; user approval of tailoring; one ATS-friendly template; English first; OpenAI initially behind a provider abstraction; reject scanned CVs with explanation rather than OCR. File size, retention, performance load, scoring thresholds and deployment details remain open.
