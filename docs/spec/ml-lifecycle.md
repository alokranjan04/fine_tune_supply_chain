# ML Data and Model Lifecycle

**Status:** Proposed workflow based on the project brief. Provider, model revision, and artifact hosting remain open.

## 1. Data generation and preparation

1. Generate approximately 3,000–5,000 examples using local Ollama model `qwen3.5:9b` (available locally and smoke-tested with JSON output). No ticket data is sent to a hosted model for Phase 2 generation. All names, orders, plants, SKUs, invoices, and SAP-like identifiers must be synthetic.
2. Cover the approved intent catalog, varying tone, typos, Hinglish, multi-issue tickets, and noisy fabricated SAP error snippets. Target approximately 10% `other` and approximately 10% ambiguous examples with `needs_human=true`; keep these scenario quotas disjoint as selected by the user. Apply the [labeling guide](labeling-guide.md) only after its examples are reviewed.
3. Deduplicate using MinHash or embedding similarity. The brief's similarity threshold is `>0.92`; record the method, model/version (if embeddings), and near-duplicate clusters. Do not split duplicates across train/validation/test.
4. Run a PII scrub (Presidio proposed), then inspect representative records and document false positives/negatives. Because inputs are synthetic, this is defense-in-depth, not permission to ingest real tickets.
5. Split train/validation/test 80/10/10 with deterministic seed and class-aware distribution where feasible. Persist split manifest and fingerprints.
6. Create a separate hand-written or hand-reviewed golden set of 150–200 records. It must not be used for training, prompt examples, threshold tuning, or iterative data selection.
7. Serialize to chat messages using the exact selected model's chat template. Validate every assistant completion against the output contract before training.

Data volume targets are starting points, not guarantees of sufficient coverage. Record actual distributions and limitations.

## 2. Baselines before training

Evaluate these on the same golden examples and output schema:

- Base 7–8B model, zero-shot.
- Same base model, five-shot prompt.
- At least one accessible frontier model/API with the same task prompt and JSON-constrained mode where supported (the brief names GPT-4o-mini and Gemini Flash).

Record provider/model version, prompt, decoding settings, timestamp, cost method, failed requests, retries, and raw measured metrics. If a frontier baseline exceeds 97% intent F1 at acceptable cost, report that honestly and reconsider training.

## 3. Fine-tuning baseline configuration

The initial candidate is QLoRA with Unsloth or Hugging Face TRL `SFTTrainer` + PEFT on an available Colab/Kaggle GPU:

| Parameter | Starting value |
|---|---|
| Quantization | 4-bit NF4 |
| LoRA rank / alpha / dropout | 16 / 32 / 0.05 |
| Target modules | `q`, `k`, `v`, `o`, `gate`, `up`, `down` projections (confirm model naming) |
| Learning rate / schedule | `2e-4` / cosine |
| Epochs | 3, with validation-loss monitoring and early stop on overfit |
| Maximum sequence length | 1024 |
| Effective batch size | 16 |
| Loss | Assistant completions only |

These are reproducible starting settings, not asserted optimal hyperparameters. Record framework/library versions, hardware, seed, tokenizer/model revision, actual effective batch calculation, and training logs. Use W&B or MLflow only after deciding whether its data handling is acceptable.

## 4. Ablations and artifacts

Change one factor at a time: LoRA rank 8/16/32 and training data size 1K/3K. Record every run in `results/runs.csv`, including unsuccessful runs. Keep baseline and candidate metrics in `results/baselines.csv` and version the exact evaluation inputs/configuration.

Save adapter or merged model, tokenizer/chat-template configuration, label catalog, serving schema, training manifest, checksums, and license/model-card references together. Do not publish real PII; publish only synthetic datasets and approved artifacts.

## 5. Promotion gates

Do not promote based on training loss alone. Require:

- Frozen golden-set results and per-intent/error analysis.
- Valid JSON and schema checks with no hidden malformed-output cases.
- Injection, privacy leakage, and escalation tests.
- Agreed latency/throughput/cost results.
- Reproducible artifact and a documented rollback target.

Use the initial quality, latency, and cost targets in [configs/evaluation.yaml](../../configs/evaluation.yaml) as promotion gates. If the fine-tuned model does not meet the agreed quality/cost trade-off, retain the simpler baseline; measured results may still show that prompting is preferable.
