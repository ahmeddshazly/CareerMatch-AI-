# ADR-002 — Expand CareerMatch AI into a job-search workspace

- Date: 19 December 2026
- Status: Scope direction approved; implementation designs pending review
- Continues ADR-001; does not replace the initial technology stack.

## Context
Job seekers need to discover and prioritize jobs, tailor materials, track applications, follow up and understand outcomes. The core CV analyzer and matcher already supply the evidence and versioning needed for these capabilities. Additional job platforms and AI clients introduce new trust boundaries.

## Decision
Retain the original 12-week MVP target. Add post-MVP increments for writing/reminders, MCP, discovery and analytics. Use authorized provider adapters, shared domain services, owner-scoped persistence, evidence-backed drafts and deterministic analytics. MCP is an adapter with narrowly scoped tools and explicit trusted confirmations for user-visible mutations. Do not auto-apply or send messages. Quality observations do not establish that a vacancy is fraudulent.

## Alternatives
- Build discovery and MCP first: fast demo but no mature candidate evidence, version history or meaningful score.
- Build a fully autonomous application agent: higher risk of unsupported claims, duplicate submissions and provider restrictions.
- Split into microservices immediately: greater operational overhead before measuring load.
- Keep only CV analysis: reduces implementation time but misses the end-to-end job search workflow.

## Consequences
The roadmap expands beyond MVP without changing the stack or first sprint. New adapters, permissions, source terms, evaluation and data retention need review. The first release remains useful without any external job feeds. Initial reminders are in-app and analytics uses SQL; no new job broker is assumed. The user owns all final approval and application decisions.

## Revisit when
Provider access or terms change, MCP transport/auth requirements are clarified, latency exceeds budgets, scheduled delivery needs durable workers, or evaluation shows a need for more advanced search or analytics infrastructure.
