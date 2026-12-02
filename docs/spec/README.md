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

[Open the updated logical system architecture diagram](../../.archify/architecture-ticket-router-20261203-000852/architecture-ticket-router.html). Its companion [candidate JSON](../../.archify/architecture-ticket-router-20261203-000852/candidate.json) is the editable source.

## Status and how to use this pack

These documents are a first-pass specification, not evidence that the system exists. Phase 1's intent catalog and evaluation targets, and the Phase 2 labeling rules, have been approved and are recorded in [configs/intents.yaml](../../configs/intents.yaml), [configs/evaluation.yaml](../../configs/evaluation.yaml), and [labeling-guide.md](labeling-guide.md). The 3,000-record Gemma audit is complete and agrees with Claude's overall verdict on 224 of 290 shared records, but neither model is ground truth. A blind 50-ticket human review sheet is ready locally; human review, correction, and the separate golden set remain. Do not train on the current data. See [project milestones](../MILESTONES.md) for counts and next steps. Provider/deployment choices and other items marked **TBD** remain open for their relevant implementation steps.

Implement in dependency order: review the generated dataset and create the isolated golden set; measure baselines; train only if the evaluation case supports it; then implement serving and deployment. Keep measured results separate from target/acceptance thresholds, and update [PROGRESS.md](../../PROGRESS.md) as phases are completed.
