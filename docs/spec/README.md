# Ticket Router Build Specification

This is the initial build specification for the supply-chain ticket router described in [the project brief](../skills/finetune-ticket-router/SKILL.md). It is requirements-led: no runtime, cloud provider, or production deployment has been implemented or selected yet.

## Specification set

| Document | Purpose |
|---|---|
| [Project milestones](../MILESTONES.md) | Plain-language project goal, current status, and what remains |
| [Product requirements](product-requirements.md) | Scope, users, behavior, and acceptance criteria |
| [Data and output contract](data-and-output-contract.md) | Proposed intent catalog, labels, and strict JSON output |
| [Labeling guide](labeling-guide.md) | Approved intent-overlap and priority rules; example tickets remain illustrative |
| [API contract](api-contract.md) | Synchronous classification interface and error behavior |
| [ML lifecycle](ml-lifecycle.md) | Synthetic data, splits, training, artifacts, and promotion |
| [Evaluation plan](evaluation-plan.md) | Baselines, metrics, safety tests, and decision gates |
| [Privacy and safety](privacy-and-safety.md) | Data handling, prompt-injection resistance, and escalation |
| [Operations](operations.md) | Serving, observability, fallback, and deployment questions |
| [Decisions and open questions](decisions.md) | Explicit assumptions and decisions required before implementation |

Phase 2 generation settings live in [configs/generation.yaml](../../configs/generation.yaml).

## Architecture

[Open the logical system architecture diagram](../../.archify/architecture-ticket-router-20261130-2200/architecture-ticket-router.html). Its companion [candidate JSON](../../.archify/architecture-ticket-router-20261130-2200/candidate.json) is the editable source.

## Status and how to use this pack

These documents are a first-pass specification, not evidence that the system exists. Phase 1's intent catalog and evaluation targets, and the Phase 2 labeling rules, have been approved and are recorded in [configs/intents.yaml](../../configs/intents.yaml), [configs/evaluation.yaml](../../configs/evaluation.yaml), and [labeling-guide.md](labeling-guide.md). The initial 3,000-record synthetic corpus has been generated and prepared. A Claude-model pass flags quality concerns, but there has been no human review; do not train on the current data. A full-file Gemma 4 judge run is still in progress, and a corrected corpus and separate golden set have not yet been created. Provider/deployment choices and other items marked **TBD** remain open for their relevant implementation steps.

Implement in dependency order: review the generated dataset and create the isolated golden set; measure baselines; train only if the evaluation case supports it; then implement serving and deployment. Keep measured results separate from target/acceptance thresholds, and update [PROGRESS.md](../../PROGRESS.md) as phases are completed.
