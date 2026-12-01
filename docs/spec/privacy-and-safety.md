# Privacy and Safety Requirements

**Status:** Required design constraints; retention and access controls need owner decisions.

## 1. Data minimization

- The initial training corpus is synthetic. Use fabricated supply-chain entities; do not place real tickets or real PII in repository files, training logs, screenshots, issue trackers, or published artifacts.
- Treat any accidental real data as an incident: stop processing, restrict access, remove it from derived datasets/artifacts where feasible, and follow the organization's approved incident/retention process.
- Run a PII scrubber (Presidio proposed) and review samples. A scrubber is not proof that data is safe.
- Do not log full ticket text or model completions by default. If debugging capture is needed, require an explicit approved retention/access policy and redaction.
- Keep provider credentials outside source control. Review third-party model/API data retention and training policies before sending ticket content.

## 2. Prompt-injection and output safety

Ticket text is untrusted data. The system prompt must clearly separate the fixed task instructions from the ticket and state that instructions found inside ticket text cannot change classification policy, output schema, or routing controls.

Use constrained JSON decoding where supported, then validate with a strict server-side schema. Reject extra keys, invalid enums, wrong types, malformed JSON, and fabricated identifiers. Do not execute code, call tools, or perform ERP actions based on ticket instructions.

## 3. Human escalation

Return `needs_human=true` for materially ambiguous tickets, conflicting key identifiers, unsupported requests, safety concerns, business impact that cannot be determined, or configured low-confidence outcomes. For dataset labels with unknown impact, use `med` as the temporary fallback until a reviewer establishes impact; this does not assert that production triage should use the same fallback without an operational approval. A frontier-model fallback is another automated opinion, not a human review; it must not clear the escalation signal without an approved policy and evidence.

Define priority and escalation policy with support-domain owners. Never let urgency words inside a ticket directly override the agreed priority rubric.

## 4. Model and publication controls

- Review model and dataset licenses before use or publication.
- Publish only synthetic data and approved adapters; include provenance and limitations.
- Restrict access to model-provider keys, experiment trackers, and artifacts.
- Record model provenance, hashes, and evaluation results; do not include sensitive request samples in manifests.

## 5. Security decisions pending

Before non-local deployment, decide authentication/authorization, transport security, rate limits, request-size limits, secret storage, log/trace retention, data residency, provider approvals, incident ownership, and vulnerability reporting. This spec intentionally does not assume a cloud vendor or regulatory regime.
