"""LLM-as-a-judge review of synthetic ticket labels via a local Ollama model.

Usage:
    python -m src.judge_labels --model gemma4:latest \
        --input data/raw/synthetic.jsonl --output data/review/judge_gemma4.jsonl

Resumable: records whose id already appears in --output are skipped.
"""
from __future__ import annotations

import argparse
import json
import sys
import time
import urllib.request
from pathlib import Path

import yaml

ROOT = Path(__file__).resolve().parents[1]

VERDICT_SCHEMA = {
    "type": "object",
    "additionalProperties": False,
    "required": [
        "intent_ok", "best_intent", "priority_ok", "best_priority",
        "needs_human_ok", "entities_ok", "ticket_realism", "issues", "verdict",
    ],
    "properties": {
        "intent_ok": {"type": "boolean"},
        "best_intent": {"type": "string"},
        "priority_ok": {"type": "boolean"},
        "best_priority": {"type": "string", "enum": ["low", "med", "high"]},
        "needs_human_ok": {"type": "boolean"},
        "entities_ok": {"type": "boolean"},
        "ticket_realism": {"type": "integer", "minimum": 1, "maximum": 5},
        "issues": {"type": "string"},
        "verdict": {"type": "string", "enum": ["accept", "fix", "reject"]},
    },
}


def system_prompt() -> str:
    cfg = yaml.safe_load((ROOT / "configs/intents.yaml").read_text(encoding="utf-8"))
    intents = "\n".join(f"- {i['id']}: {i['description']}" for i in cfg["intents"])
    return f"""You are a strict data-quality reviewer for a supply-chain ticket classifier.
Given a ticket and its PROPOSED label, judge whether the label is correct under these rules.

INTENTS (exactly one primary intent):
{intents}

BOUNDARY RULES:
- order_status = order confirmation/processing; shipment_tracking = carrier, tracking number, or location request.
- delivery_delay when lateness/missed/at-risk delivery is the main problem, even if they also ask where it is.
- stock_shortage = an identified order/request cannot be met in quantity; product_availability = general/prospective question.
- invoice_mismatch = discrepancy asserted on an issued invoice; price_query = price/charge question with no asserted invoice discrepancy.
- order_cancellation if the requested action is to cancel; purchase_order_change if changing details while keeping the PO active.
- Multiple issues: label the main requested action.
- "other" only when no listed intent applies; never use "other" to encode uncertainty.

PRIORITY (business impact, NOT urgent wording):
- low: routine, no material near-term disruption or deadline at risk.
- med: a near-term deadline or workflow is at risk, but no active major interruption.
- high: an active or imminent material supply, production, or customer-service disruption is described.
Words like "urgent" or "ASAP" alone must not raise priority.

NEEDS_HUMAN:
- true if two intents remain materially plausible and the main action is unclear, or the intent is "other", or impact cannot be determined.
- false for a clear single-intent ticket.

ENTITIES: order_no, plant, sku must be copied verbatim from the ticket when present, else null.
Do not put invoice numbers, supplier ids, or PO-unrelated ids in these fields.

TICKET REALISM (1-5): 5 = reads like a real business email; 1 = incoherent, templated, or the label is stated inside the ticket.

VERDICT: accept (all correct), fix (ticket is usable but some label field is wrong), reject (ticket is incoherent, unrealistic, or unlabelable).
In "issues", give a one-sentence reason (empty string if accept). best_intent must be one of the intent ids."""


def ollama_chat(endpoint: str, model: str, system: str, user: str, timeout: int) -> str:
    body = {
        "model": model,
        "stream": False,
        "think": False,
        "format": VERDICT_SCHEMA,
        "options": {"temperature": 0},
        "messages": [{"role": "system", "content": system}, {"role": "user", "content": user}],
    }
    req = urllib.request.Request(
        endpoint.rstrip("/") + "/api/chat",
        data=json.dumps(body).encode(),
        headers={"Content-Type": "application/json"},
    )
    with urllib.request.urlopen(req, timeout=timeout) as resp:
        return json.loads(resp.read())["message"]["content"]


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--model", default="gemma4:latest")
    ap.add_argument("--input", default=str(ROOT / "data/raw/synthetic.jsonl"))
    ap.add_argument("--output", default=str(ROOT / "data/review/judge_gemma4.jsonl"))
    ap.add_argument("--endpoint", default="http://127.0.0.1:11434")
    ap.add_argument("--limit", type=int, default=0)
    ap.add_argument("--timeout", type=int, default=300)
    args = ap.parse_args(argv)

    out = Path(args.output)
    out.parent.mkdir(parents=True, exist_ok=True)
    done = set()
    if out.exists():
        done = {json.loads(l)["id"] for l in out.read_text(encoding="utf-8").splitlines() if l.strip()}

    rows = [json.loads(l) for l in Path(args.input).read_text(encoding="utf-8").splitlines() if l.strip()]
    todo = [r for r in rows if r["id"] not in done]
    if args.limit:
        todo = todo[: args.limit]
    system = system_prompt()
    t0 = time.time()
    with out.open("a", encoding="utf-8") as fh:
        for n, r in enumerate(todo, 1):
            user = f"TICKET:\n{r['ticket']}\n\nPROPOSED LABEL:\n{json.dumps(r['label'])}"
            rec = {"id": r["id"], "judge_model": args.model}
            for attempt in range(3):
                try:
                    rec.update(json.loads(ollama_chat(args.endpoint, args.model, system, user, args.timeout)))
                    break
                except Exception as e:  # noqa: BLE001 - record and retry
                    rec["error"] = f"{type(e).__name__}: {e}"
            fh.write(json.dumps(rec) + "\n")
            fh.flush()
            if n % 50 == 0:
                rate = (time.time() - t0) / n
                print(f"{n}/{len(todo)}  {rate:.1f}s/rec  eta {rate * (len(todo) - n) / 60:.0f} min", flush=True)
    print(f"done: {len(todo)} judged -> {out}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
