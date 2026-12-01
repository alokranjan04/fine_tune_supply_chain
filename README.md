# Supply-Chain Ticket Router

A spec-led project to classify supply-chain support tickets and extract a small,
strictly structured result for ticket routing. The system is intended to assist
support staff; it does not read or change live ERP data.

## Project status — not ready for training

The initial synthetic dataset contains 2,998 processed records:

- 2,398 training records
- 299 validation records
- 301 test records

Claude supplied model verdicts for 290 sampled examples; these are a second
model's opinions, **not human review or ground truth**. They flag priority
inflation, ambiguous-boundary errors, repetitive `other` examples, and entity
issues. **Do not use the committed processed dataset for training or treat its
splits as a quality-checked test set.**

As of 1 December 2026 19:36 +05:30, Gemma 4 had judged 761/3,000 records, with no
errors or duplicate output records reported. On the 82 sampled records both
models had covered, Gemma repeated 0 of Claude's 9 priority flags; current
evidence says not to rely on Gemma for priority triage. No person has reviewed
the labels yet. The corrected dataset, human adjudication, separate
150–200-record golden set, model baselines, fine-tuning decision, and serving
application are not complete. See [the milestone tracker](docs/MILESTONES.md).

## Data handling

The committed dataset files under `data/processed/` are synthetic and scrubbed, but
their labels have not passed human review and are retained only as historical
evidence. The raw generated source is intentionally excluded: it contains
email- and phone-shaped text and should not be published. Real ticket data must not
be added to this repository.

## Local development

Use Python 3.12 and install the pinned project dependencies:

```powershell
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe -m unittest discover -s tests -v
```

The optional synthetic-data generator uses a local Ollama server. The revised
prompt/configuration is draft and must not be used to overwrite the active corpus.
The active judge run reads the existing raw file. After it completes and is
calibrated, generate a new versioned file, for example:

```powershell
.\.venv\Scripts\python.exe src\gen_data.py --output data\raw\synthetic-v5.jsonl
```

Raw outputs are kept locally and ignored by Git. Do not prepare or train on the new
version until its labels have passed human review. See
[`configs/generation.yaml`](configs/generation.yaml) for the draft quotas and
[`docs/spec/labeling-guide.md`](docs/spec/labeling-guide.md) for approved boundaries.
The historical raw output must not be overwritten while it is under review.

Once the new corpus is reviewed, prepare that exact input path with:

```powershell
.\.venv\Scripts\python.exe src\prepare.py --input data\raw\synthetic-v5.jsonl --output-dir data\processed-v5
```

## Project documents

- [Goal and milestone status](docs/MILESTONES.md)
- [Current progress](PROGRESS.md)
- [Build specification index](docs/spec/README.md)
- [Approved intent catalog](configs/intents.yaml)
- [Strict output schema](configs/output.schema.json)
- [Evaluation targets](configs/evaluation.yaml)
