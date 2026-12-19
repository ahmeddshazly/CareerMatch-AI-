# CareerMatch AI — Documentation update v0.2

19 December 2026. Revised planning bundle; no application code or deployment changes.

## Start here
- [SRS](docs/SRS.md): product requirements and feature-specific acceptance criteria.
- [Roadmap](docs/Roadmap.md): original MVP and phased expansion.
- [Architecture](docs/Architecture.md): stack, module boundaries and operational design.
- [Architecture diagrams](docs/Architecture_Diagrams.md): Mermaid flows and component relationships.
- [Database design](docs/Database_Design.md): logical schema and constraints.
- [API specification](docs/API_Specification.md): REST and MCP draft contracts.
- [AI evaluation](docs/AI_Evaluation.md): reproducibility, safety and measurable evaluation gates.
- [ADR-001](docs/adr/001-initial-architecture.md) and [ADR-002](docs/adr/002-job-search-workspace.md): architecture rationale and scope expansion.
- [AGENTS.md](AGENTS.md): coding-agent workflow and constraints.

## What changed
FR-00–FR-06 and the existing stack remain the baseline. FR-07 adds discovery; FR-08 writing; FR-09 follow-ups; FR-10 MCP; FR-11 analytics and listing observations. The first 12 weeks remain focused on the core application. Post-MVP additions are phased and require separate implementation review. Provider availability, terms and API credentials have not been verified. No automatic external submissions.

## Integrate into the repository
Merge the docs/ folder and AGENTS.md into the existing repository. Review diffs rather than overwriting any newer changes in your IDE. This README is a documentation index; merge its links into the existing product README if that file already exists. Commit the documentation as a separate change, for example:

```text
docs: expand CareerMatch AI roadmap with discovery, MCP and application intelligence
```

Continue the agreed Sprint 1 task. Do not implement the expansion yet.
