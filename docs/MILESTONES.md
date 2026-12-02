# Project Goal and Milestones

**Status snapshot:** 1 December 2026

## What are we building?

We are building and testing a tool that reads a supply-chain support ticket and returns a small, predictable JSON result:

- what the ticket is about (one of 19 business categories, or `other`);
- any order number, plant, and SKU explicitly present;
- the ticket's priority; and
- whether a person should review it.

The tool is meant to help route tickets. It will not update an ERP system, look up live order data, or make decisions on behalf of support staff.

The project is testing whether a smaller open model can do this job accurately and affordably. Fine-tuning is an option, not a requirement: if a prompted model performs better, that is a valid result.

## Where we are now

**The specifications and initial data-preparation work are done, but the first dataset has not passed human review and is not ready for training.** The 290-record Claude verdict file and the completed full-file Gemma 4 run are model opinions, not human ground truth. A blind 50-ticket adjudication sheet is ready locally, but no person has reviewed the labels and no golden set has been created. No model has been fine-tuned, benchmarked, or put into a running application.

Completed so far:

- Agreed on the intent catalog, output format, initial quality targets, and labeling rules.
- Created the architecture and build-specification documents.
- Built and tested a local synthetic-data generator and preparation pipeline.
- Generated 3,000 synthetic examples locally. After removing 2 near-duplicates, 2,998 remain:
  - 2,398 training examples
  - 299 validation examples
  - 301 test examples
- Checked output schema validity and confirmed the processed tickets contain no email-shaped text.
- The revised data pipeline has 18 passing tests.
- Model-based reviews are complete: Claude supplied verdicts on 290 sampled records, and Gemma 4 produced judgments for all 3,000 IDs.

Important: these are **machine-generated examples**, not human-approved labels. Passing software checks does not prove that the intent, priority, or escalation label is correct.

## Current model-audit status

The Claude-model sample flags substantial issues in the initial corpus, but it is **not a human quality gate**:

| Group | Model opinions | Accept | Fix | Reject |
|---|---:|---:|---:|---:|
| Standard | 190 | 145 | 43 | 2 |
| Ambiguous | 50 | 39 | 11 | 0 |
| `other` | 50 | 49 | 0 | 1 |

As of 3 December 2026 00:17 +05:30, Gemma had produced structured judgments for all 3,000 unique IDs, with no duplicate or malformed JSONL rows. One record (`syn-002669`) contains a timeout marker as well as a complete `accept` verdict; the judge script retries but leaves the earlier error marker when a later attempt succeeds. On all 290 records covered by both models, their overall verdicts matched on 224. Claude flagged 57, Gemma flagged 35, and both flagged 13 (44 Claude-only and 22 Gemma-only). Claude proposed a priority change on 36 records; Gemma flagged priority on 3, with no overlap. This is model-to-model comparison, not accuracy against human labels; do not rely on Gemma to identify priority errors. A blind 50-ticket sheet is ready locally: it includes all 39 priority-signal disagreements plus 11 additional overall verdict disagreements, without exposing existing labels or model opinions to the reviewer.

The reported concerns include over-high priorities, ambiguous-boundary errors, repetitive dock/check-in examples in `other`, and missed or ungrounded entities. Address-change and human-escalation rules have been clarified. The revised generator is draft; it adds a 5% standard-review slice, caps dock-themed `other` examples at 15%, and uses a 70% low / 25% med / 5% high priority mix within `other` based on explicit impact evidence. These proportions are synthetic training choices, not production-frequency estimates. Write any corrected data to a new versioned file after a person reviews disagreement cases. Do not train on or interpret the current processed splits as a quality-checked test set.

## Milestone tracker

| ID | Milestone | Status | What that means |
|---|---|---|---|
| M0 | Agree on the project and system shape | **Complete** | The initial product scope, build specifications, and logical architecture have been documented. Hosting and deployment choices are still open. |
| M1 | Agree on labels and success measures | **Complete** | The 20 output intent values, JSON schema, Phase 2 labeling rules, and initial evaluation targets are recorded. |
| M2 | Build the local data tools | **Complete** | Local generation, privacy scrubbing, duplicate removal, split creation, and schema checks are implemented. The 18-test suite passes; this verifies software behavior, not dataset label quality. |
| M3 | Generate and prepare training examples | **Blocked — no human quality gate yet** | The initial 3,000 examples were prepared, but two model-based audits raise unresolved quality concerns. Human review, corrected labels, and a new prepared version remain. |
| M4 | Review the examples and create a separate answer key | **In progress — model audits complete; human review pending** | Claude supplied opinions on 290 examples and Gemma judged all 3,000 IDs. A blind 50-ticket review sheet is ready locally; a person must adjudicate it before correction, then create 150–200 separate human-reviewed evaluation examples. Keep the golden set out of training and prompt tuning. |
| M5 | Measure existing models before training | **Pending** | Run the selected base model with no examples and with five examples, plus an agreed prompted frontier-model baseline, on the same golden set. Record real scores, speed, and cost. |
| M6 | Decide whether fine-tuning is worthwhile | **Pending** | Use the baseline results to decide whether to train. If training is justified, run QLoRA experiments and record reproducible settings and artifacts. |
| M7 | Compare models and check failure cases | **Pending** | Measure the candidate on the frozen golden set; review errors, safety, privacy, and escalation behavior. Compare against the agreed targets and baselines. |
| M8 | Build and test the serving application | **Pending** | Implement the API, input/output validation, bounded retry and escalation/fallback behavior; measure latency and throughput on selected hardware. |
| M9 | Package the results and release decision | **Pending** | Write up measured results, costs, limitations, and the final recommendation. Do not claim success using unmeasured estimates. |

### Overall phase status

- **Phase 1 — Task specification:** complete.
- **Phase 2 — Synthetic data:** initial generation and preparation complete; human review, correction, and the separate golden set remain.
- **Phases 3–7 — Baselines, training, evaluation, serving, and write-up:** pending.

## What needs to happen next?

1. **Get human adjudication.** Have a person fill the blind 50-ticket sheet using the approved labeling guide, especially checking disputed priority labels. Neither model is ground truth.
2. **Correct and regenerate.** Follow the approved boundaries and priorities, write a new versioned corpus, and repeat data-quality and privacy checks. Do not overwrite the current source or processed evidence.
3. **Create the golden set.** Prepare 150–200 separate examples with human-reviewed answers. These examples are the project's exam: do not train on them or use them to tune prompts.
4. **Run baseline comparisons.** Measure the existing models on that same exam before spending time training.
5. **Make the training decision and build the application.** Fine-tune only if measurements justify it; evaluate against the frozen exam and report actual quality, latency, and cost.

## A few terms

- **Synthetic examples:** made-up tickets produced by a local model. They are useful for development but can contain incorrect labels.
- **Train split:** examples used to teach a model.
- **Validation split:** examples used during training to make development decisions.
- **Test split:** held-out generated examples used for additional checks.
- **Golden set:** a separate, human-checked evaluation set. It must not be used to train or tune the model.
- **Baseline:** a model's measured performance before fine-tuning.
- **Fine-tuning / QLoRA:** additional training that adapts an existing model to this task.
- **Macro-F1:** a score that gives each intent equal weight, including less common intents.

## Links to the working files

- [Current project progress](../PROGRESS.md)
- [Build specification index](spec/README.md)
- [Approved intent catalog](../configs/intents.yaml)
- [Output JSON schema](../configs/output.schema.json)
- [Labeling guide](spec/labeling-guide.md)
- [Evaluation targets](../configs/evaluation.yaml)
- [Dataset manifest](../data/processed/manifest.json)
