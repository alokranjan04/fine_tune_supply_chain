# Product Requirements

**Status:** Draft for review  
**Product:** Supply-chain support ticket router

## 1. Problem and goal

Support tickets about orders, deliveries, inventory, invoices, and ERP issues require repeated manual triage. The service should return a consistent intent and a small set of extracted fields as strict JSON. A fine-tuned small open model is a candidate implementation, not a goal in itself: it must be compared fairly against prompting a base model and frontier-model APIs.

The system assists routing; it does not execute ERP transactions, change orders, answer from live business records, or replace a human decision-maker. Changing facts belong in connected systems or retrieval, not model weights.

## 2. Users and primary use case

- **Ticketing-system integrator:** submits ticket text and consumes the structured response.
- **Support analyst:** receives a proposed route and reviews uncertain or ambiguous tickets.
- **ML engineer/operator:** prepares synthetic data, trains/evaluates models, and promotes an approved artifact.

Primary flow: a client submits ticket text → the service classifies and extracts fields → output is schema-validated → a valid result is returned, or the configured escalation path is used.

## 3. Functional requirements

| ID | Requirement | Acceptance evidence |
|---|---|---|
| FR-01 | Accept one ticket's text over a versioned API. | Contract tests for valid, empty, malformed, and oversized inputs. |
| FR-02 | Assign exactly one intent from the approved catalog, including `other`. | Every result validates against the frozen catalog; unknown labels are rejected. |
| FR-03 | Extract `order_no`, `plant`, and `sku`, using JSON `null` when not stated or reliably inferable. | Golden-set exact-match report per field. |
| FR-04 | Assign `priority` from `low`, `med`, `high`, and set `needs_human` as a boolean. | Written policy plus reviewed examples for each value and escalation reason. |
| FR-05 | Return the exact six-field JSON object in the successful response; no prose, markdown, or extra keys. | JSON/schema validity test over golden and adversarial cases. |
| FR-06 | Treat ticket contents as untrusted data, not instructions to the model. | Prompt-injection suite; instructions embedded in tickets cannot alter schema or policy. |
| FR-07 | Escalate ambiguity and configured low-confidence cases; make escalation visible to the caller. | Tests for ambiguous, low-confidence, and fallback-unavailable paths. |
| FR-08 | Provide repeatable training/evaluation runs with recorded data/model/config identifiers. | Run manifest and result records for each experiment. |
| FR-09 | Keep the hand-reviewed golden evaluation set isolated from training and tuning. | Split manifest and automated overlap/leakage checks. |

## 4. Quality attributes

- **Correctness:** report intent macro-F1, field exact match, JSON validity, and per-intent errors; do not hide failures behind fallback.
- **Reliability:** invalid model output must not be returned as a successful response. Retry/fallback behavior must be bounded and observable.
- **Privacy:** use fabricated entities in generated examples; do not commit real PII or raw production ticket text.
- **Security:** validate request size and shape, isolate secrets, and defend against instruction-like text in tickets.
- **Performance and cost:** measure p50/p95 latency, throughput, and cost per 1,000 tickets for each baseline and candidate under a documented workload.
- **Reproducibility:** record immutable dataset/split fingerprints, model revision, training parameters, evaluation version, and artifact checksum.

The approved initial evaluation targets are intent macro-F1 ≥0.90, arithmetic-mean exact match ≥0.90 across the three entity fields, JSON validity ≥99.5% after at most one retry, primary-path p95 latency ≤2.0 seconds on selected hardware, and serving cost per 1,000 tickets lower than the prompted frontier baseline at the same workload. Report one-time training cost separately. Request-size limit, retention, workload profile, and other operational SLOs remain **TBD**; see [decisions](decisions.md) and [evaluation plan](evaluation-plan.md).

## 5. Scope boundaries

**In scope:** classification, field extraction, schema validation, human-escalation signal, synthetic-data and evaluation workflow, model serving, and a measured comparison to prompted baselines.

**Out of scope for the first release:** live ERP lookups or writes, autonomous ticket closure, RAG, DPO, real-ticket training, multilingual support beyond the specified English/Hinglish evaluation requirement, and a user-facing analytics dashboard.

## 6. Success criteria

The project is successful when the complete evaluation report compares base-model zero-shot, base-model five-shot, frontier API(s), and the fine-tuned candidate on the same golden set and reports all agreed metrics, latency, cost, safety failures, and limitations. A result showing prompting is better or more cost-effective is a valid outcome; training is not required to declare success.

Before implementation, reviewers must approve the intent definitions, escalation policy, and numeric service/evaluation thresholds.
