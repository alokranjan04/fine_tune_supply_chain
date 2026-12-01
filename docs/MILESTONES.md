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

**The specifications and initial data-preparation work are done, but the first dataset has not passed human review and is not ready for training.** The 290-record Claude verdict file is a model's opinion, not human ground truth. A full-file Gemma 4 run is still in progress, and no human review or golden-set creation has happened. No model has been fine-tuned, benchmarked, or put into a running application.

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
- Two model-based reviews are in progress: Claude supplied verdicts on 290 sampled records, and Gemma 4 is judging the full file.

Important: these are **machine-generated examples**, not human-approved labels. Passing software checks does not prove that the intent, priority, or escalation label is correct.

## Current model-audit status

The Claude-model sample flags substantial issues in the initial corpus, but it is **not a human quality gate**:

| Group | Model opinions | Accept | Fix | Reject |
|---|---:|---:|---:|---:|
| Standard | 190 | 145 | 43 | 2 |
| Ambiguous | 50 | 39 | 11 | 0 |
| `other` | 50 | 49 | 0 | 1 |

As of 1 December 2026 19:36 +05:30, Gemma had judged 761/3,000 records, with no errors or duplicate output records reported and about two hours remaining. Of the 82 sampled records covered by both models, Claude flagged 18, Gemma flagged 13, and both flagged 7. Gemma repeated 0 of Claude's 9 priority flags and said priority was fine on 98% of records assessed. This is early model-to-model agreement, not accuracy against human labels; do not rely on Gemma to identify priority errors. Its intent/entity judgments may still help triage. Candidate intent disagreements include 000485, 000572, and 000718; candidate priority disagreements include 000254 and 000300. A person should review about 50 records where the models disagree before data remediation.

The reported concerns include over-high priorities, ambiguous-boundary errors, repetitive dock/check-in examples in `other`, and missed or ungrounded entities. Address-change and human-escalation rules have been clarified. The revised generator is draft; it adds a 5% standard-review slice, caps dock-themed `other` examples at 15%, and uses a 70% low / 25% med / 5% high priority mix within `other` based on explicit impact evidence. These proportions are synthetic training choices, not production-frequency estimates. It must write to a new versioned file only after the active judge completes and a person reviews disagreement cases. Do not train on or interpret the current processed splits as a quality-checked test set.

## Milestone tracker

| ID | Milestone | Status | What that means |
|---|---|---|---|
| M0 | Agree on the project and system shape | **Complete** | The initial product scope, build specifications, and logical architecture have been documented. Hosting and deployment choices are still open. |
| M1 | Agree on labels and success measures | **Complete** | The 20 output intent values, JSON schema, Phase 2 labeling rules, and initial evaluation targets are recorded. |
| M2 | Build the local data tools | **Complete** | Local generation, privacy scrubbing, duplicate removal, split creation, and schema checks are implemented. The 18-test suite passes; this verifies software behavior, not dataset label quality. |
| M3 | Generate and prepare training examples | **Blocked — no human quality gate yet** | The initial 3,000 examples were prepared, but two model-based audits raise unresolved quality concerns. Human review, corrected labels, and a new prepared version remain. |
| M4 | Review the examples and create a separate answer key | **In progress — model audits running; human review pending** | Claude supplied opinions on 290 examples; Gemma has judged 761/3,000 so far. Let the run finish, compare model disagreements, have a person adjudicate about 50 disputed records, then create 150–200 separate human-reviewed evaluation examples. Keep the golden set out of training and prompt tuning. |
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

1. **Finish the Gemma run.** Verify errors, duplicates, and missing IDs; compare the two model opinions on the 290-record sample. Do not treat either model as ground truth, especially for priority.
2. **Get human adjudication.** Have a person review about 50 cases where the model opinions differ, including disputed priority labels.
3. **Correct and regenerate.** Follow the approved boundaries and priorities, write a new versioned corpus, and repeat data-quality and privacy checks. Do not overwrite the current source or processed evidence.
4. **Create the golden set.** Prepare 150–200 separate examples with human-reviewed answers. These examples are the project's exam: do not train on them or use them to tune prompts.
5. **Run baseline comparisons.** Measure the existing models on that same exam before spending time training.
6. **Make the training decision and build the application.** Fine-tune only if measurements justify it; evaluate against the frozen exam and report actual quality, latency, and cost.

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
