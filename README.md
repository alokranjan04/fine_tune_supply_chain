# Supply-Chain Ticket Router

A spec-led project to classify supply-chain support tickets and extract a small,
strictly structured result for ticket routing. The system is intended to assist
support staff; it does not read or change live ERP data.

## Project status

The intent catalog, output schema, labeling rules, local data pipeline, and initial
synthetic dataset are in place. The processed dataset contains 2,998 records:

- 2,398 training records
- 299 validation records
- 301 test records

The generated labels still need human review. The separate 150–200-record golden
evaluation set, model baselines, fine-tuning decision, and serving application are
not complete. See [the milestone tracker](docs/MILESTONES.md) for the goal and
remaining work.

## Data handling

The committed dataset files under `data/processed/` are synthetic, scrubbed, and
formatted for model training. The raw generated source is intentionally excluded:
it contains email- and phone-shaped text and should not be published. Real ticket
data must not be added to this repository.

## Local development

Use Python 3.12 and install the pinned project dependencies:

```powershell
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe -m unittest discover -s tests -v
```

The optional synthetic-data generator uses a local Ollama server. See
[`configs/generation.yaml`](configs/generation.yaml) for its model and quotas.
To regenerate the raw corpus, run:

```powershell
.\.venv\Scripts\python.exe src\gen_data.py --resume
```

The raw output is kept locally and ignored by Git. Prepare the locally generated
data with:

```powershell
.\.venv\Scripts\python.exe src\prepare.py
```

## Project documents

- [Goal and milestone status](docs/MILESTONES.md)
- [Current progress](PROGRESS.md)
- [Build specification index](docs/spec/README.md)
- [Approved intent catalog](configs/intents.yaml)
- [Strict output schema](configs/output.schema.json)
- [Evaluation targets](configs/evaluation.yaml)
