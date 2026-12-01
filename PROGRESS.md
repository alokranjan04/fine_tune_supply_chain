# Project Progress

Read this file at the start of each work session. For a plain-language goal and milestone tracker, see [docs/MILESTONES.md](docs/MILESTONES.md). The source brief is [docs/skills/finetune-ticket-router/SKILL.md](docs/skills/finetune-ticket-router/SKILL.md); the current build-spec index is [docs/spec/README.md](docs/spec/README.md).

## Current status

**Phase 1 complete; Phase 2 generation/preparation complete, review pending.** The intent catalog, strict output schema, initial evaluation targets, and Phase 2 labeling rules are approved. Local Ollama `qwen3.5:9b` generated 3,000 synthetic records. Preparation removed 2 near-duplicates and produced 2,998 records split 2,398/299/301 (train/validation/test). Full-output checks confirmed schema-valid assistant labels and no email-like residuals; `TEST`-marked synthetic identifiers are retained. The nine pipeline tests pass. The generated labels still need human review, and the separate golden set has not been created. No baseline benchmark or trained model exists yet.

The architecture diagram passed automated validate/deliver/check/browser-check gates and was visually inspected from browser captures. One secondary route crossover and two multi-bend offline routes remain; a positions-only repair increased crossings, so the prior passing layout was retained.

## Phases

| Phase | Status | Exit evidence |
|---|---|---|
| 1. Task specification | Done | `configs/intents.yaml`, `configs/output.schema.json`, `configs/evaluation.yaml`, and synchronized specification docs |
| 2. Synthetic data | Generation/preparation done; review pending | 2,998 scrubbed/split records and manifest exist; human review and isolated golden set remain |
| 3. Baselines | Not started | Same-golden baseline report |
| 4. QLoRA training | Not started | Reproducible run records and adapter |
| 5. Evaluation | Not started | Frozen-set metrics, confusion matrix, error and safety analysis |
| 6. Serving | Not started | Validated API, load-test report, fallback policy |
| 7. Write-up | Not started | Measured README/results, limitations, and publication review |

## Next actions

1. Human-review the generated examples, especially `other`, ambiguous, and priority labels; correct or remove low-quality examples.
2. Hand-write or human-review a separate golden set of 150–200 records.
3. Run base-model and prompted-model baselines on the same golden set before deciding whether to fine-tune.

See [docs/MILESTONES.md](docs/MILESTONES.md) for a plain-language explanation of the goal, completed work, and remaining milestones.
