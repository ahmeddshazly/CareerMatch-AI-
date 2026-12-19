<div align="center">

# CareerMatch AI

**Find the right jobs. Understand your fit. Apply with confidence.**

An AI-powered job application workspace that turns a candidate's experience into
evidence-based job matches, tailored CVs, and organized applications.

![Status](https://img.shields.io/badge/status-in%20development-EAB308)
![Frontend](https://img.shields.io/badge/Next.js-TypeScript-000000)
![Backend](https://img.shields.io/badge/FastAPI-Python-009688)
![Database](https://img.shields.io/badge/PostgreSQL-4169E1)
![AI](https://img.shields.io/badge/AI-OpenAI-412991)

[Features](#features) · [Architecture](#architecture) · [Roadmap](#roadmap) · [Documentation](#documentation)

</div>

---

## Overview

Job hunting involves more than finding a vacancy. Candidates need to understand
how their CV is parsed, identify missing evidence, tailor their experience to each
role and keep track of their applications across multiple platforms.

CareerMatch AI brings these workflows together in one place. Rather than relying
on generic AI-generated CVs, it builds a structured profile of the candidate's
actual experience and uses that evidence to guide each application.

**Project status:** In development. The architecture and requirements are
documented; the features below describe the intended product, not a live service.

## Features

| Core workflow | Description |
| :--- | :--- |
| **CV analysis** | Upload PDF or DOCX files, extract structured experience and receive an explainable ATS compatibility score with actionable recommendations. |
| **Job matching** | Compare a CV against a job description, distinguish required and preferred skills, and identify matched, partial and missing evidence. |
| **Candidate knowledge base** | Discover relevant experience missing from the CV, confirm it with the candidate and reuse verified facts across applications. |
| **Intelligent CV tailoring** | Rewrite and prioritize relevant achievements without inventing skills, employment history or metrics. Review changes and export approved versions as PDF or DOCX. |
| **Application tracking** | Organize jobs by application status and keep the exact CV version associated with each submission. |

### Planned extensions

- **Job discovery:** Find, normalize, deduplicate and rank opportunities from authorized job-search integrations.
- **Application writing:** Generate evidence-backed cover letters and answers to application questions.
- **Follow-up reminders:** Identify applications that need attention and prepare drafts for the candidate to review.
- **MCP integration:** Expose scoped CareerMatch capabilities to compatible AI assistants through the Model Context Protocol.
- **Application intelligence:** Analyze response rates, interview conversion, CV versions and signs of potentially stale or duplicate listings.

Listing-quality signals are indicators, not proof that a vacancy is fraudulent.
The candidate retains control over application decisions and external submissions.

## How it works

```mermaid
flowchart TD
    A["Upload CV"] --> B["Parse and analyze"]
    B --> C["ATS feedback"]
    D["Add job description"] --> E["Extract requirements"]
    B --> F["Match candidate evidence"]
    E --> F
    F --> G["Score and explain gaps"]
    G --> H["Confirm additional experience"]
    H --> I["Generate tailored CV"]
    G --> I
    I --> J["Review and approve"]
    J --> K["Export and track application"]
```

The ATS compatibility score evaluates document structure and parseability. The
job match score evaluates evidence against a specific vacancy. These are separate,
explainable product scores, not predictions of a proprietary employer ATS or
guarantees of an interview.

## Architecture

CareerMatch AI uses a **modular monolith** with clear domain boundaries. This
keeps initial development and deployment simple while allowing individual
workloads to evolve independently if usage and measurements justify it.

```mermaid
flowchart LR
    U["Candidate"] --> UI["Next.js web app"]
    UI --> API["FastAPI application"]
    AUTH["Supabase Auth"] --> UI
    API --> AUTH
    subgraph Core["Backend domain modules"]
        DOC["Documents and ATS"]
        JOB["Jobs and matching"]
        KB["Candidate knowledge"]
        TAILOR["CV tailoring"]
        TRACK["Applications"]
    end
    API --> Core
    Core --> DB[("PostgreSQL")]
    DOC --> STORAGE["Private document storage"]
    Core --> LLM["LLM provider adapter"]
    LLM --> AI["OpenAI API"]
    MCP["MCP clients - planned"] -.-> API
```

### Engineering principles

- **Evidence before generation:** AI-generated claims must trace back to source documents or candidate-confirmed facts.
- **Deterministic scoring:** Versioned rules and normalized inputs make scores reproducible and deductions explainable.
- **Reliability by design:** Explicit validation, failure handling and idempotent analysis requests.
- **Privacy by default:** Owner-scoped data access, private document storage and controlled AI data handling.
- **Measured AI quality:** Evaluation datasets, regression tests and checks for unsupported claims, extraction accuracy and match quality.

## Technology stack

| Layer | Technologies |
| :--- | :--- |
| Frontend | Next.js, React, TypeScript |
| Backend | Python, FastAPI, Pydantic |
| Database | PostgreSQL, SQLAlchemy, Alembic |
| Authentication | Supabase Auth |
| AI | OpenAI API, structured outputs, provider abstraction |
| Storage | Private object storage, local development adapter |
| Delivery | Docker, GitHub Actions |
| Target deployment | Vercel frontend, containerized backend |

These are the selected architecture technologies. Additional infrastructure such
as queues, vector databases or Kubernetes will be introduced only when justified
by functional requirements or measured bottlenecks.

## Roadmap

### Core release

| Milestone | Target |
| :--- | :--- |
| v0.1 | Foundation, authentication, CV upload and parsing |
| v0.2 | ATS analysis and recommendations |
| v0.3 | Job description matching and gap analysis |
| v0.4 | Candidate knowledge base |
| v0.5 | CV tailoring, review and export |
| v1.0 | Application tracking, evaluation, security and deployment |

### Beyond v1.0

Application writing and reminders → MCP integration → external job discovery →
application analytics and listing-quality signals.

See the [release roadmap](docs/Roadmap.md) for milestones, dependencies and release gates.

## Getting started

The project is currently in its initial development phase. Reproducible
installation commands, environment configuration and local development
instructions will be published alongside the working application scaffold.

## Documentation

| Document | Purpose |
| :--- | :--- |
| [Software requirements](docs/SRS.md) | Feature scope, functional requirements and acceptance criteria |
| [System architecture](docs/Architecture.md) | Technology choices, module boundaries and operational design |
| [Architecture diagrams](docs/Architecture_Diagrams.md) | Component relationships and sequence diagrams |
| [Database design](docs/Database_Design.md) | Data models, ownership constraints and relationships |
| [API specification](docs/API_Specification.md) | REST endpoints and planned MCP contracts |
| [AI evaluation](docs/AI_Evaluation.md) | Evaluation methodology, quality metrics and release gates |
| [Release roadmap](docs/Roadmap.md) | MVP milestones and future development |
| [Architecture decisions](docs/adr/001-initial-architecture.md) | Initial architecture rationale |
| [Job-search expansion ADR](docs/adr/002-job-search-workspace.md) | Scope and trade-offs for the planned expansion |

---

<div align="center">

Built by [Ahmed ElShazly](https://github.com/ahmeddshazly)

</div>
