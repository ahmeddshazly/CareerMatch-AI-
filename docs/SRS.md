# CareerMatch AI — Software Requirements Specification
Version 0.2 | Draft | 19 December 2026

## 1. Purpose and scope
CareerMatch AI helps individual job seekers analyze CV compatibility, match job descriptions, discover undocumented qualifications, tailor CVs and track applications. The first release prioritizes parsing and matching and retains FR-00 through FR-06 as its MVP. The expansion (FR-07 through FR-11) adds job discovery, application writing, follow-ups, MCP access and application intelligence. Recruiter tools, learning recommendations, interview coaching and automatic submission remain out of scope.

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
| FR-02.10 | Evidence | Every positive match links to supporting CV text or a confirmed candidate fact, with provenance. |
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

### FR-07 — Job discovery and aggregation (post-MVP)
**User story:** As a job seeker, I want relevant jobs from multiple sources in one place.

| ID | Requirement | Acceptance criterion |
|---|---|---|
| FR-07.01 | Preferences | User can save target roles, locations, remote preference, language and salary expectations. Unknown salary/language is explicitly labeled. |
| FR-07.02 | Provider adapters | Each enabled, authorized provider returns normalized listings with source, external ID, URL, retrieved time and known posting date. Adzuna, OpenWeb Ninja and Agentur für Arbeit are candidates, subject to access and terms verification. |
| FR-07.03 | Search and filters | User can search and filter normalized jobs by selected preferences; missing metadata never becomes an invented value. |
| FR-07.04 | Deduplication | Repeated provider IDs do not create duplicate listings; likely cross-source duplicates are grouped with original links preserved and can be ungrouped. |
| FR-07.05 | Ranking | User can select a CV and analyze saved listings using FR-02; results show fit score, mandatory gaps and evidence. Unanalyzed results are labeled rather than assigned a fabricated score. |
| FR-07.06 | Provider failure | If one source times out or is rate limited, successful sources remain visible and failures/staleness are labeled. |
| FR-07.07 | Save or import | User can explicitly save an external listing as an immutable job revision. Manual job-description import works independently of provider availability. |
| FR-07.08 | Source policy | Only authorized APIs or permitted ingestion methods are used; no unauthorized LinkedIn/Indeed scraping or bypassing access controls. |

### FR-08 — Application writing assistant (post-MVP)
| ID | Requirement | Acceptance criterion |
|---|---|---|
| FR-08.01 | Draft types | User can create cover letters, recruiter outreach, application summaries/headlines and screening-question answers for a saved job. |
| FR-08.02 | Evidence | Each candidate claim links to confirmed facts or CV evidence; missing information prompts clarification instead of invented numbers or experience. |
| FR-08.03 | Tone and length | User can set language, tone and length, edit drafts and regenerate without overwriting earlier versions. |
| FR-08.04 | Review | Drafts are clearly labeled until approved; approved content can be copied/exported. No message is sent or application submitted automatically. |
| FR-08.05 | Version link | Approved drafts retain job revision, CV version, fact snapshot and generation metadata. |

### FR-09 — Follow-ups and reminders (post-MVP)
| ID | Requirement | Acceptance criterion |
|---|---|---|
| FR-09.01 | Scheduling | User can create, edit, snooze or cancel a reminder linked to an application; local time is displayed correctly from UTC. |
| FR-09.02 | Due list | Due/overdue reminders surface in the dashboard and are not duplicated by refresh or retries. |
| FR-09.03 | Follow-up draft | User can generate an evidence-based follow-up message using stored application history and edit it. |
| FR-09.04 | Completion | User can mark reminders done; terminal application states cancel future pending reminders atomically. |
| FR-09.05 | Delivery scope | Initial reminders are in-app; optional external notifications require opt-in and separate delivery/retry design. |

### FR-10 — MCP integration (post-MVP)
| ID | Requirement | Acceptance criterion |
|---|---|---|
| FR-10.01 | Authorized tools | An authenticated compatible MCP client can list permitted tools and read/search only its user's data through the same domain services and authorization as the web API. |
| FR-10.02 | Read-only access | Tools can list saved jobs, retrieve analyses, retrieve selected profile evidence, list due follow-ups and retrieve analytics when enabled. |
| FR-10.03 | Draft operations | Tools can request analysis or drafts with bounded execution, explicit scope and idempotency; output remains unapproved. |
| FR-10.04 | Confirmed mutations | Application status changes, saves and other user-visible mutations require explicit user confirmation bound to actor, action and exact payload; replay or expiry is rejected. |
| FR-10.05 | Safety | Untrusted listings and model outputs cannot elevate permissions, approve their own writes, disclose credentials or trigger external submissions. Tool calls are audited without raw confidential content. |
| FR-10.06 | Interoperability | At least one configured MCP client is tested end to end; disabled or unauthorized tools are unavailable and failures return actionable errors. |

### FR-11 — Application analytics and listing quality signals (post-MVP)
| ID | Requirement | Acceptance criterion |
|---|---|---|
| FR-11.01 | Funnel | Dashboard counts distinct applications reaching applied, screening/interviewing, offer and closed outcomes within a defined cohort; zero denominators display unavailable. |
| FR-11.02 | Trends | User can filter by date range, role, source and status; response rate and interview conversion use documented denominators. |
| FR-11.03 | CV comparison | User can compare response/interview rates by submitted CV version; sample sizes are displayed and no causal or statistical claims are made without evidence. |
| FR-11.04 | Listing signals | Show sourced observations such as repeated posting, likely duplicate, expired link or user-reported nonresponse with timestamp and reason. Never present these as proof a job is fake. |
| FR-11.05 | User controls | User can hide, snooze or unblock a listing/company; preferences are private, reversible and applied to discovery results. |
| FR-11.06 | Next actions | Dashboard shows upcoming follow-ups, missing evidence and applications awaiting action; actions remain under user control. |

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

Additional requirements for expansion:

| ID | Category | Proposed requirement |
|---|---|---|
| NFR-16 | Integration resilience | Bound provider timeouts, respect rate limits, expose partial results and preserve source provenance. |
| NFR-17 | MCP authorization | Least-privilege scopes, per-call ownership validation, revocation and explicit confirmations for mutations. |
| NFR-18 | External data | Validate allowed sources, sanitize imported content, prevent arbitrary URL fetches and respect provider terms/retention. |
| NFR-19 | Analytics integrity | Version metric definitions; use application events and submitted CV snapshots, not model estimates. |

## 5. AI evaluation
Create a labeled CV/job dataset. Measure extraction accuracy, requirement classification, matching precision/recall, unsupported claims, evidence accuracy, schema compliance, latency and cost. Acceptance thresholds are provisional in AI_Evaluation.md; no measured results yet. Expansion adds duplicate detection, writing claim integrity, MCP authorization and analytics correctness testing.

## 6. Open product decisions
Proposed defaults, not approved: multi-user SaaS; pasted job descriptions; user approval of tailoring; one ATS-friendly template; English first; OpenAI initially behind a provider abstraction; reject scanned CVs with explanation rather than OCR. File size, retention, performance load, scoring thresholds and deployment details remain open. Provider access, MCP transport/auth details, listing freshness rules, confirmation UX and notification channels require design review before implementation.
