# Project Progress

Read this file at the start of each work session. For a plain-language goal and milestone tracker, see [docs/MILESTONES.md](docs/MILESTONES.md). The source brief is [docs/skills/finetune-ticket-router/SKILL.md](docs/skills/finetune-ticket-router/SKILL.md); the current build-spec index is [docs/spec/README.md](docs/spec/README.md).

## Current status

**Phase 1 complete; Phase 2 is blocked pending human review. Do not train on the current corpus.** The initial 3,000-record run was prepared into 2,998 records split 2,398/299/301. A Claude-model pass supplied verdicts for 290 sampled records (standard: 145 accept / 43 fix / 2 reject; ambiguous: 39 accept / 11 fix; `other`: 49 accept / 0 fix / 1 reject). These are a second model's opinions, **not human labels or ground truth**. They flag concerns about priority inflation, ambiguous boundaries, repetitive `other` topics, and entity/label issues.

As of 1 December 2026 19:36 +05:30, the Gemma 4 run had judged 761/3,000 records, with no errors or duplicate output records reported and about two hours remaining. On the 82 sampled records covered by both models, Claude flagged 18, Gemma flagged 13, and both flagged 7. Gemma agreed with 0 of Claude's 9 priority flags; it marked priority as fine on 98% of the records assessed. This makes Gemma unsuitable as the priority arbiter based on current evidence. Its intent and entity results remain potentially useful for triage, but neither model is ground truth. No human review has happened yet.

The approved remediation policy now gives `address_change` precedence for any billing/delivery address change, escalates clear-intent tickets when impact is unclear or identifiers conflict, and uses `med` until a reviewer determines unknown impact. A revised generator (prompt v5) is being prepared with a 5% standard-review slice, a 15% cap on dock-themed `other` examples, and a synthetic `other` priority mix of 70% low / 25% med / 5% high. These are generation-balancing choices, not estimates of production frequencies. The current raw corpus, processed splits, and active judge output remain unchanged. The revised generator configuration is draft; do not regenerate until the judge run is complete and approximately 50 model-disagreement cases have been reviewed by a person.

No separate golden set, baseline benchmark, trained model, or running application exists yet.

The architecture diagram passed automated validate/deliver/check/browser-check gates and was visually inspected from browser captures. One secondary route crossover and two multi-bend offline routes remain; a positions-only repair increased crossings, so the prior passing layout was retained.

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

1. Let the active Gemma 4 judge run finish; check all IDs, errors, and duplicates, then compare its results with the Claude-model opinions on the 290-record sample.
2. Have a person review about 50 records where the two models disagree, with special attention to priority; use those labels—not either model—as the ground truth for deciding remediation.
3. Apply the approved labeling rules and produce a corrected, versioned dataset without overwriting current evidence; re-run privacy, entity, schema, diversity, and split checks.
4. Hand-write or human-review a separate golden set of 150–200 records.
5. Run base-model and prompted-model baselines on the same golden set before deciding whether to fine-tune.

See [docs/MILESTONES.md](docs/MILESTONES.md) for a plain-language explanation of the goal, completed work, and remaining milestones.
