# CareerMatch AI — Architecture diagrams

Version 0.2 | Proposed expansion | 19 December 2026

These diagrams show the intended design. Boxes are logical components, not individually deployed microservices.

Sprint 1 implements only the following foundation path. The product diagrams below remain the target design for subsequent sprints.

```mermaid
flowchart LR
  B[Browser status page] --> F[Local Next.js frontend]
  B -->|Readiness request| A[FastAPI in Compose]
  A -->|SELECT 1 via SQLAlchemy| DB[(PostgreSQL in Compose)]
  CI[GitHub Actions] --> T[Lint types tests migrations and smoke checks]
```

## 1. System context

```mermaid
flowchart LR
  U[Job seeker] --> W[CareerMatch web application]
  W --> I[Supabase Auth]
  W --> A[FastAPI service]
  A --> DB[(PostgreSQL)]
  A --> S[(Private document storage)]
  A --> L[LLM provider]
  A --> O[Telemetry and logs]
```

## 2. Container / deployment view

```mermaid
flowchart TB
  B[Browser] --> F[Next.js on Vercel]
  B -->|Bearer token over HTTPS| A[Containerized FastAPI API]
  B -->|Sign in| ID[Managed Supabase Auth]
  A -->|Verify token| ID
  subgraph Backend runtime
    A --> D[Domain modules]
    D --> R[SQLAlchemy repositories]
    D --> P[LLM provider interface]
    D --> T[Storage adapter]
  end
  R --> DB[(PostgreSQL)]
  P --> AI[OpenAI]
  T --> S[(Private object storage)]
  A --> M[Structured telemetry]
```

## 3. Backend module relationships

```mermaid
flowchart TB
  API[FastAPI routes and authorization]
  API --> DOC[Documents and CV versions]
  API --> JOB[Jobs and requirements]
  API --> ATS[ATS analyzer]
  API --> MATCH[Job matcher]
  API --> KNOW[Candidate knowledge base]
  API --> TAILOR[CV tailoring]
  API --> APPS[Application tracker]
  DOC --> PARSER[Document parser]
  DOC --> STORE[Storage adapter]
  ATS --> DOC
  MATCH --> DOC
  MATCH --> JOB
  MATCH --> KNOW
  TAILOR --> MATCH
  TAILOR --> KNOW
  TAILOR --> DOC
  APPS --> JOB
  APPS --> DOC
  PARSER --> LLM[LLM provider interface]
  JOB --> LLM
  MATCH --> LLM
  TAILOR --> LLM
  ATS --> RULES[Deterministic scoring]
  MATCH --> RULES
```

## 4. CV upload and ATS analysis

```mermaid
sequenceDiagram
  actor User
  participant UI as Next.js
  participant API as FastAPI
  participant S as Private storage
  participant DB as PostgreSQL
  participant P as Document parser
  participant L as LLM provider
  User->>UI: Select CV
  UI->>API: POST /api/v1/cvs (multipart)
  API->>API: Verify identity and file
  API->>S: Store private object
  API->>DB: Save immutable CV version
  API-->>UI: 201 CV version
  UI->>API: POST /api/v1/cv-versions/version_id/ats-analyses
  API->>DB: Create idempotent analysis record
  API->>P: Extract text and provenance
  P-->>API: Normalized text and layout signals
  API->>L: Structured extraction with evidence
  L-->>API: Candidate fields
  API->>API: Validate schema and evidence, calculate score
  API->>DB: Persist result and scoring rule version
  API-->>UI: 201 succeeded analysis
  UI-->>User: Score, deductions and recommended changes
  Note over API,DB: On timeout, mark failed and allow explicit retry
```

## 5. Job matching and confirmation

```mermaid
sequenceDiagram
  actor User
  participant UI
  participant API
  participant DB
  participant LLM
  User->>UI: Paste job description
  UI->>API: POST /api/v1/jobs
  API->>LLM: Classify requirements and evidence
  LLM-->>API: Structured requirements
  API->>DB: Save immutable job snapshot
  API-->>UI: 201 job
  UI->>API: POST /api/v1/matches
  API->>DB: Load CV version and confirmed facts
  API->>LLM: Compare requirements to supplied evidence
  LLM-->>API: Match status and evidence IDs
  API->>API: Validate links and calculate weighted score
  API->>DB: Save match result
  API-->>UI: Score, mandatory gaps and uncertainties
  User->>UI: Confirm additional experience
  UI->>API: POST /api/v1/facts
  API->>DB: Save fact with user-confirmed provenance
  Note over User,DB: Reanalysis creates a new result with exact input snapshot
```

## 6. CV tailoring and approval

```mermaid
flowchart TD
  A[Selected CV and match result] --> B[Retrieve confirmed facts]
  B --> C[Produce proposed revisions]
  C --> D{All claims supported?}
  D -->|No| E[Reject or flag unsupported suggestions]
  D -->|Yes| F[Show before and after]
  E --> F
  F --> G{User approves?}
  G -->|Edit or reject| F
  G -->|Yes| H[Create new immutable CV version]
  H --> I[Recalculate analyses]
  H --> J[Export approved PDF or DOCX]
```

## 7. Future durable asynchronous processing

Only implement when measured synchronous limits justify it.

```mermaid
flowchart LR
  A[API] -->|Create persisted job| DB[(PostgreSQL)]
  A -->|Enqueue after commit or outbox| Q[Redis or durable broker]
  Q --> W[Worker]
  W --> L[Parser and LLM]
  W -->|Persist result| DB
  F[Frontend] -->|Poll status| A
  W -->|Retry transient failure| Q
```

## 8. Job discovery and matching (post-MVP)

```mermaid
sequenceDiagram
  actor User
  participant UI as Next.js
  participant API as FastAPI
  participant D as Discovery module
  participant P as Approved providers
  participant DB as PostgreSQL
  User->>UI: Search with preferences
  UI->>API: POST /discovery/search
  API->>D: Search within request budget
  D->>P: Request authorized listings
  P-->>D: Listings or provider-specific error
  D->>D: Normalize and group likely duplicates
  D->>DB: Store allowed listings and source metadata
  D-->>API: Results and provider statuses
  API-->>UI: Listings with freshness and warnings
  User->>UI: Save listing
  UI->>API: POST /discovery/listings/id/save
  API->>DB: Save immutable job revision
  API-->>UI: Job revision ID
  UI->>API: POST /matches
  API->>DB: Store existing evidence-based match
  API-->>UI: Score and gaps
```

## 9. MCP authorization and confirmation (post-MVP)

```mermaid
sequenceDiagram
  actor User
  participant C as MCP client
  participant M as MCP adapter
  participant S as Domain services
  participant UI as Trusted web UI
  participant DB as PostgreSQL
  C->>M: Authenticated tool request
  M->>M: Verify identity and scope
  alt Read or explicitly delegated draft operation
    M->>S: Invoke owner-scoped service
    S->>DB: Read data or persist unapproved draft
    S-->>M: Validated result
    M-->>C: Result
  else User-visible mutation
    M->>S: Request confirmation for exact action
    S->>DB: Save expiring pending confirmation
    M-->>C: Confirmation required
    User->>UI: Review and approve exact action
    UI->>S: Approve with trusted session
    S->>DB: Record approval
    C->>M: Execute with confirmation ID
    M->>S: Verify payload and authorization
    S->>DB: Consume confirmation and write in transaction
    S-->>M: Result and audit reference
    M-->>C: Confirmed result
  end
```

## 10. Application intelligence (post-MVP)

```mermaid
flowchart LR
  A[Application tracker] --> E[(Status events)]
  A --> V[(Submitted CV references)]
  A --> R[(Reminders)]
  E --> M[Deterministic analytics]
  V --> M
  R --> D[User dashboard]
  M --> D
  L[Provider observations] --> Q[Listing quality signals]
  Q --> D
  D --> H[User hide or snooze controls]
```
