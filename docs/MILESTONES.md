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

**The specifications and data-preparation work are done. The generated examples still need human quality review. No model has been fine-tuned, benchmarked, or put into a running application.**

Completed so far:

- Agreed on the intent catalog, output format, initial quality targets, and labeling rules.
- Created the architecture and build-specification documents.
- Built and tested a local synthetic-data generator and preparation pipeline.
- Generated 3,000 synthetic examples locally. After removing 2 near-duplicates, 2,998 remain:
  - 2,398 training examples
  - 299 validation examples
  - 301 test examples
- Checked output schema validity and confirmed the processed tickets contain no email-shaped text.
- All 9 pipeline tests pass.

Important: these are **machine-generated examples**, not human-approved labels. Passing software checks does not prove that the intent, priority, or escalation label is correct.

## Milestone tracker

| ID | Milestone | Status | What that means |
|---|---|---|---|
| M0 | Agree on the project and system shape | **Complete** | The initial product scope, build specifications, and logical architecture have been documented. Hosting and deployment choices are still open. |
| M1 | Agree on labels and success measures | **Complete** | The 20 output intent values, JSON schema, Phase 2 labeling rules, and initial evaluation targets are recorded. |
| M2 | Build the local data tools | **Complete** | Local generation, privacy scrubbing, duplicate removal, split creation, and schema checks are implemented. The 9 tests pass. |
| M3 | Generate and prepare training examples | **Complete — human review pending** | 3,000 examples were generated; 2 duplicates were removed; 2,998 were split into train, validation, and test files. Labels have not been comprehensively reviewed by a person. |
| M4 | Review the examples and create a separate answer key | **Pending** | Review and correct/remove poor generated examples. Create 150–200 hand-written or human-reviewed evaluation examples. Keep this golden set out of training and prompt tuning. |
| M5 | Measure existing models before training | **Pending** | Run the selected base model with no examples and with five examples, plus an agreed prompted frontier-model baseline, on the same golden set. Record real scores, speed, and cost. |
| M6 | Decide whether fine-tuning is worthwhile | **Pending** | Use the baseline results to decide whether to train. If training is justified, run QLoRA experiments and record reproducible settings and artifacts. |
| M7 | Compare models and check failure cases | **Pending** | Measure the candidate on the frozen golden set; review errors, safety, privacy, and escalation behavior. Compare against the agreed targets and baselines. |
| M8 | Build and test the serving application | **Pending** | Implement the API, input/output validation, bounded retry and escalation/fallback behavior; measure latency and throughput on selected hardware. |
| M9 | Package the results and release decision | **Pending** | Write up measured results, costs, limitations, and the final recommendation. Do not claim success using unmeasured estimates. |

### Overall phase status

- **Phase 1 — Task specification:** complete.
- **Phase 2 — Synthetic data:** generation and preparation complete; human review and the separate golden set remain.
- **Phases 3–7 — Baselines, training, evaluation, serving, and write-up:** pending.

## What needs to happen next?

1. **Review the generated examples.** Check whether the ticket and its label agree, especially for `other`, ambiguous cases, and priority. Correct or remove bad examples before training.
2. **Create the golden set.** Prepare 150–200 separate examples with reviewed answers. These examples are the project's exam: do not train on them or use them to tune prompts.
3. **Run baseline comparisons.** Measure the existing models on that same exam before spending time training.
4. **Make the training decision.** Fine-tune only if the measurements show a reason to do so. Then evaluate any trained model using the same frozen exam.
5. **Build the application and report.** Implement serving only after the desired model and fallback behavior are clear; report actual quality, latency, and cost.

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
