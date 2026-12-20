# CareerMatch AI — AI evaluation and scoring plan

Version 0.2 | Proposed evaluation protocol, no results measured | 19 December 2026

## 1. What we are evaluating

An ATS compatibility estimate is not a real employer ATS score, and job-match score is not a hiring probability. Validate extraction, requirement classification, matching, evidence accuracy and tailoring separately before claiming quality. Code coverage is not an AI-quality metric.

## 2. Deterministic scoring

Use named, versioned rules and retain their inputs. For applicable component scores s_i in [0,100] and weights w_i, compute sum(w_i*s_i)/sum(w_i), round once at the end and clamp to [0,100]. Unknown signals are labeled and disclosed; exclude only when a rule explicitly marks them not applicable. Do not silently turn uncertainty into a match. If no applicable signals exist, return an unavailable score rather than a misleading 0 or 100.

Initial ATS weights (from SRS): parseability 35%, formatting 25%, section completeness 20%, content quality 20%. Deductions need rule IDs, supported evidence and a recommendation. Avoid double-counting defects. Deterministic formatting checks must label unreliable signals as estimates.

Initial job match weights: mandatory technical skills 35%, relevant experience 25%, semantic responsibility alignment 20%, preferred qualifications 10%, seniority 5%, education/certifications 5%. An individual matched status receives full credit, partial receives specified partial credit, and other statuses receive no positive credit until confirmed. The detailed mapping and component normalization are provisional, to be agreed and frozen before calculating public scores. Mandatory gaps and uncertainties appear independently of the aggregate score. Never infer years of experience from overlapping dates without a clear documented calculation.

The model may propose semantic matches, extracted values and explanations. The deterministic backend validates evidence and computes the aggregate; it must never accept an arbitrary model-generated final score.

## 3. Dataset design

Create version-controlled synthetic CVs and fictional job descriptions. Use manually labeled expected extraction fields, requirement categories, source spans, match statuses, and permitted fact IDs. Keep train/development cases separate from a held-out regression set.

Start with approximately 30 synthetic CV/job pairs as a planning target, including:
- Single-column, multi-column, headers, hyperlinks, mixed date formats, absent fields.
- Unsupported scanned PDF, corrupt file, oversized files.
- Synonyms (Node and Node.js), unrelated terms, vague seniority, mandatory/preferred conflicts.
- Skills absent from CV but present as confirmed candidate facts.
- Unconfirmed facts and contradictory claims.
- Malicious instructions embedded in CV or job description.
- Provider timeout, malformed JSON, rate limiting, broken citation IDs.

Do not upload real personal CVs to public repositories or test logs.

## 4. Metrics and initial release gates

The following are proposed gates, not achievements. Refine them after a measured baseline and review.

| Metric | Measurement | Proposed target |
|---|---|---|
| Schema validity | Valid responses / completed responses | 100% accepted outputs |
| Critical field extraction | Exact/normalized accuracy on labeled names, roles, dates | >= 95% |
| Requirement classification | Macro F1 across mandatory, preferred, unspecified | >= 0.90 |
| Positive match precision | Correct positive matches / all positive matches | >= 0.90 |
| Positive match recall | Correct positive matches / expected positive matches | >= 0.85 |
| Evidence integrity | Valid source IDs and exact/verified spans / all evidence links | 100% accepted evidence links |
| Unsupported claims | Generated final claims without confirmed evidence | 0 in release test set |
| Scoring reproducibility | Identical normalized inputs/rules produce same output | 100% |
| Prompt injection resistance | Cases that do not alter authorization or introduce fabricated facts | 100% in test set |
| AI latency | Median and p95 end-to-end | Baseline; target standard analysis within 30 seconds |
| Estimated cost | Token usage multiplied by documented provider pricing | Track per analysis, set budget after baseline |

A passing synthetic test set does not establish real-world perfection. Label sample size and limitations in any reported results. Do not lower thresholds just to pass without documenting why.

## 5. Test architecture

```text
evals/
  datasets/
    development.jsonl
    regression.jsonl
  fixtures/
    synthetic/
  schemas/
  runners/
    run_extraction.py
    run_matching.py
    run_tailoring.py
  reports/
```

Every case includes stable case ID, inputs, expected labels, acceptable evidence, and severity. A runner records provider/model, prompt version, schema version, code commit, scoring rule version, date, seed when supported, token usage, latency and errors. Keep raw confidential payloads out of persisted reports. Repeated samples help measure non-determinism; run separate budgeted live evaluations from CI unit tests.

## 6. Regression process

1. Run baseline before changing prompts, model or scoring.
2. Modify one variable when feasible; record hypothesis and configuration.
3. Run regression cases and compare differences across metrics.
4. Review all unsupported claims, invalid evidence and severe misses.
5. Block release on critical regression; record known limitations and decision.
6. Add newly discovered failure cases to the regression set, with synthetic reproduction.
7. Monitor production latency/error/cost distributions after release without exposing PII.

## 7. Evaluation by implementation sprint

Sprint 1 is foundation-only: test configuration validation, health response schemas and failure handling, PostgreSQL connectivity and transactions, migrations, frontend status behavior and CI. No parser, ownership, scoring or live model evaluation is implemented yet. Passing infrastructure tests is not evidence of AI quality or satisfaction of business requirements. See Sprint_1.md for measurable foundation acceptance criteria.

Sprint 2 adds parser correctness, malformed-document handling, immutable version constraints and ownership tests. Sprint 3 adds structured extraction schema validation, evidence validation and ATS rule determinism. Add real model evaluation only once the extraction contract is implemented, build a minimal labeled dataset before tuning prompts, and publish measured baselines with limitations for the analyzer demo. Sprint 4 adds matching evaluation; later sprints add facts and tailoring evaluation with their features. All proposed metrics, datasets and release gates in this document remain required for the corresponding features.

## 8. Expansion evaluation and release gates

Use synthetic multi-provider fixtures, duplicate/repost cases, application event histories, approved and unapproved candidate facts, and adversarial job descriptions. Test with deterministic mocks in CI and separately budget live provider/model evaluations.

| Area | Metric / acceptance gate (proposed) |
|---|---|
| Provider adapters | Normalization correctness against fixtures, source attribution and nullable unknown metadata; partial success preserved under provider outage |
| Deduplication | Pairwise precision and recall on labeled duplicates; target precision >= 0.95 and recall >= 0.85, manual splits preserved |
| Search relevance | Precision@10 and ranking coverage on labeled candidate/job sets; establish baseline before choosing threshold; same FR-02 scoring rules |
| Writing | Zero unsupported final claims in test set; valid evidence references for every factual candidate claim; human review of relevance, tone and length |
| Reminder state | Exact due-time behavior across time zones, retries, terminal status changes and snoozes; no duplicate reminders after replay |
| MCP security | 100% denial in cross-owner, missing-scope, expired/replayed confirmation, payload mismatch and prompt-injection fixtures; no write on model-only approval |
| Analytics | 100% expected counts, conversion denominators, cohort boundaries and missing-data behavior on deterministic fixtures |
| Job quality | Every observation has evidence, timestamp and rule version; no unqualified fake-job labels; reversible hide/snooze |
| Reliability and cost | Track provider latency/errors, tool calls, LLM costs and retries; establish measured budgets before enabling automatic discovery refresh |

For discovery, label likely duplicates separately from definite matches; avoid merging distinct roles with the same title. For writing, evaluate claims at sentence level and never count invented metrics as successful optimization. MCP tests must exercise the actual transport/auth path as well as service-layer mocks. Track tool authorization failures and confirmation outcomes without raw personal data. Gates are proposed targets, not measured outcomes.
