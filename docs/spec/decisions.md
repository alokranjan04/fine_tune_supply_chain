# Decisions and Open Questions

This log separates what the brief specifies from assumptions that must not silently become product behavior.

## Established by the project brief

| Topic | Brief requirement |
|---|---|
| Task | Classify supply-chain support tickets and extract structured fields |
| Model direction | Compare a 7–8B open instruct model (Qwen 2.5 7B or Llama 3.1 8B) against prompted frontier models |
| Output | Six fields: intent, order number, plant, SKU, priority, human-escalation boolean |
| Intent count | 19 business intents plus `other` |
| Data | 3–5K synthetic examples, roughly 10% `other`, roughly 10% ambiguous with human escalation |
| Evaluation | 150–200 isolated golden examples; same set for baseline/fine-tune comparisons |
| Training | QLoRA starting settings and rank/data-size ablations specified in the skill brief |
| Serving | FastAPI/Pydantic, schema validation, bounded retry, optional fallback, load/cost evaluation |

## Proposal and approval status

| ID | Proposal | Decision needed from |
|---|---|---|
| D-01 | Use the 19 names/definitions in [Data and Output Contract](data-and-output-contract.md). | Approved for Phase 1; operational boundaries are recorded in the Phase 2 labeling guide |
| D-02 | Keep API success object exactly six fields; no confidence or explanation in it. | Shape follows the project brief; confirm client integration before release |
| D-03 | Treat `needs_human=true` as an escalation signal even when a frontier fallback is configured. | Support operations owner |
| D-04 | Do not use real tickets for initial training; retain no raw request text in logs by default. | Data/privacy owner |
| D-05 | Keep the system logical and provider-neutral until hosting/security constraints are known. | Product/engineering owner |
| D-06 | Use the initial quality, latency, and cost targets in [configs/evaluation.yaml](../../configs/evaluation.yaml). | Approved for Phase 1; workload profile/hardware still required for final measurement |
| D-07 | Generate Phase 2 synthetic examples locally with Ollama `qwen3.5:9b`; keep `other` and ambiguous scenario quotas disjoint. | Initial 3,000-record run completed. A Claude-model sample flags quality issues, but no person has reviewed the labels; revised prompt is draft |
| D-08 | `address_change` takes precedence for any billing or delivery address change, regardless of whether it is on an order or customer record. | Approved by the project owner |
| D-09 | Escalate clear-intent tickets when business impact is unknown or key identifiers conflict; use `med` as the temporary priority fallback for unknown impact. Reserve 5% of standard examples in the synthetic generator for these review cases. Within `other`, use a 70% low / 25% med / 5% high priority mix based on stated impact and cap dock-themed examples at 15%. | Approved by the project owner; these proportions are a training mix, not production-frequency estimates |

## Blocking questions before implementation

1. **Dataset quality:** Claude's 290-record verdict file and Gemma's completed 3,000-record run are model opinions, not ground truth. On their 290 shared records, overall verdicts matched 224 times; Claude proposed 36 priority changes and Gemma flagged 3, with no overlap. A blind 50-ticket human review sheet is ready locally; have a person adjudicate it before correcting or regenerating.
2. **Golden set:** Which 150–200 hand-written or hand-reviewed examples will form the isolated evaluation set?
3. **Human workflow:** Who receives `needs_human`, through what system, and what happens if no reviewer is available?
4. **Fallback:** Is frontier fallback approved for ticket content? Which provider/model, data-retention terms, budget ceiling, deadline, and failure semantics?
5. **Evaluation setup:** Which exact hardware and request/concurrency profile will be used to measure the approved latency targets? What escalation precision/recall is required?
6. **Model selection:** Which candidate model/license and exact revision are allowed? Is GPU access available and which environment is preferred?
7. **API security:** Who calls the service? What authentication, authorization, rate limit, request size, and network boundary apply?
8. **Operations:** What are deployment target/region, availability objective, data retention, telemetry, and incident owner?
9. **Generation:** The initial local Ollama corpus has not passed a human quality gate. Do not train on it or interpret its test-split performance; use a new versioned output after model-disagreement adjudication and human review.

Until these are answered, work can proceed on synthetic-data tooling, but training, production fallback, and deployment must remain blocked or explicitly configurable. The initial evaluation thresholds are approved; the workload profile and hardware still need to be recorded before final measurement.
