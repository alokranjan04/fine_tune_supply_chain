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

As of 3 December 2026 00:17 +05:30, Gemma 4 had produced structured judgments
for all 3,000 unique IDs. One row (`syn-002669`) retains a timeout marker beside
a complete `accept` verdict because the judge script does not clear earlier
retry errors after success. Of the 290 records covered by both models, their
overall verdicts matched on 224; Claude flagged 57 and Gemma 35. Claude proposed
36 priority changes, while Gemma flagged priority on 3, with no overlap. These
are model opinions, not human ground truth, and Gemma should not be trusted as
the priority arbiter. A blind 50-ticket human review sheet is ready locally;
no person has reviewed the labels yet. The corrected dataset, separate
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
The full-file judge has completed, but the blind human review and correction
gate remain. Only after human review should a corrected dataset be generated to
a new versioned file, for example:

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
