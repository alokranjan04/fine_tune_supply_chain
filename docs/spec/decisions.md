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
| D-07 | Generate Phase 2 synthetic examples locally with Ollama `qwen3.5:9b`; keep `other` and ambiguous scenario quotas disjoint. | Selected and completed: 3,000 generated records; human quality review remains |

## Blocking questions before implementation

1. **Dataset quality:** Which generated labels need correction or removal during human review, especially for `other`, ambiguous, and priority cases?
2. **Golden set:** Which 150–200 hand-written or hand-reviewed examples will form the isolated evaluation set?
3. **Human workflow:** Who receives `needs_human`, through what system, and what happens if no reviewer is available?
4. **Fallback:** Is frontier fallback approved for ticket content? Which provider/model, data-retention terms, budget ceiling, deadline, and failure semantics?
5. **Evaluation setup:** Which exact hardware and request/concurrency profile will be used to measure the approved latency targets? What escalation precision/recall is required?
6. **Model selection:** Which candidate model/license and exact revision are allowed? Is GPU access available and which environment is preferred?
7. **API security:** Who calls the service? What authentication, authorization, rate limit, request size, and network boundary apply?
8. **Operations:** What are deployment target/region, availability objective, data retention, telemetry, and incident owner?
9. **Generation:** Local Ollama generation has produced the initial synthetic corpus. Review those records before training or interpreting their test-split performance.

Until these are answered, work can proceed on synthetic-data tooling, but final label generation, production fallback, and deployment must remain blocked or explicitly configurable. The initial evaluation thresholds are approved; the workload profile and hardware still need to be recorded before final measurement.
