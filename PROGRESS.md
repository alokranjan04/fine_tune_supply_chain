# Project Progress

Read this file at the start of each work session. For a plain-language goal and milestone tracker, see [docs/MILESTONES.md](docs/MILESTONES.md). The source brief is [docs/skills/finetune-ticket-router/SKILL.md](docs/skills/finetune-ticket-router/SKILL.md); the current build-spec index is [docs/spec/README.md](docs/spec/README.md).

## Current status

**Phase 1 complete; Phase 2 is blocked pending human review. Do not train on the current corpus.** The initial 3,000-record run was prepared into 2,998 records split 2,398/299/301. A Claude-model pass supplied verdicts for 290 sampled records (standard: 145 accept / 43 fix / 2 reject; ambiguous: 39 accept / 11 fix; `other`: 49 accept / 0 fix / 1 reject). These are a second model's opinions, **not human labels or ground truth**. They flag concerns about priority inflation, ambiguous boundaries, repetitive `other` topics, and entity/label issues.

The full-file Gemma 4 run is complete: all 3,000 unique IDs have structured judgments, with no duplicate or malformed JSONL rows. One row (`syn-002669`) retains a `TimeoutError` marker alongside a complete `accept` verdict; the judge script retries requests but does not clear an earlier error marker after a later success. On all 290 records covered by both models, their overall verdicts matched on 224 records. Claude flagged 57, Gemma flagged 35, and both flagged 13 (44 Claude-only and 22 Gemma-only). Claude proposed a priority change on 36 records; Gemma flagged priority on 3, with no overlap. Neither model is ground truth, and Gemma is not a reliable priority arbiter. The blind 50-ticket human review sheet is ready locally at `data/review/human_adjudication_blind.csv`; no person has reviewed its labels yet.

The approved remediation policy now gives `address_change` precedence for any billing/delivery address change, escalates clear-intent tickets when impact is unclear or identifiers conflict, and uses `med` until a reviewer determines unknown impact. The revised generator (prompt v5, currently draft) includes a 5% standard-review slice, a 15% cap on dock-themed `other` examples, and a synthetic `other` priority mix of 70% low / 25% med / 5% high. These are generation-balancing choices, not estimates of production frequencies. The current raw corpus, processed splits, and judge output remain unchanged. Do not regenerate until about 50 disagreement cases have been reviewed by a person.

No separate golden set, baseline benchmark, trained model, or running application exists yet.

The updated architecture diagram passed automated validate/deliver/check/browser-check gates and its browser captures were inspected. One crossover remains between the optional fallback and artifact-promotion routes, along with several multi-bend connectors.

## Phases

| Phase | Status | Exit evidence |
|---|---|---|
| 1. Task specification | Done | `configs/intents.yaml`, `configs/output.schema.json`, `configs/evaluation.yaml`, and synchronized specification docs |
| 2. Synthetic data | **Blocked: human quality gate pending** | Initial 2,998 scrubbed/split records exist but are not training-ready; human adjudication and corrected data are required |
| 3. Baselines | Not started | Same-golden baseline report |
| 4. QLoRA training | Not started | Reproducible run records and adapter |
| 5. Evaluation | Not started | Frozen-set metrics, confusion matrix, error and safety analysis |
| 6. Serving | Not started | Validated API, load-test report, fallback policy |
| 7. Write-up | Not started | Measured README/results, limitations, and publication review |

## Next actions

1. Have a person complete the blind 50-ticket review sheet against the approved labeling guide; keep the reviewer blind to existing labels and model opinions.
2. Use the human decisions—not either model—as ground truth for deciding remediation; produce a corrected, versioned dataset without overwriting current evidence, then rerun privacy, entity, schema, diversity, and split checks.
3. Hand-write or human-review a separate golden set of 150–200 records.
4. Run base-model and prompted-model baselines on the same golden set before deciding whether to fine-tune.

See [docs/MILESTONES.md](docs/MILESTONES.md) for a plain-language explanation of the goal, completed work, and remaining milestones.
