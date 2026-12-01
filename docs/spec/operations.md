# Serving and Operations

**Status:** Proposed logical operations; deployment details are unselected.

## 1. Logical serving behavior

1. FastAPI accepts a request and validates content type, body size, and required ticket text.
2. The service creates/propagates a request correlation ID without adding it to the six-field classification object.
3. The selected model is invoked through a versioned inference adapter. The initial candidate is vLLM serving a LoRA adapter directly (`--enable-lora`) or a merged adapter.
4. Guided JSON decoding may constrain generation; server-side validation remains mandatory.
5. A bounded schema-repair retry may be used. Record pre-repair and post-repair validity; never silently convert a failure into success.
6. Low-confidence and `needs_human` outcomes follow the approved policy. Optional frontier fallback is disabled until provider, cost ceiling, timeout, privacy approval, and failure behavior are defined.
7. Return a valid result or an explicit error/escalation response.

## 2. Observability

Collect aggregate request counts, status/error codes, model and adapter revision, validation/retry/fallback counts, latency, tokens/cost where available, and serving resource utilization. Avoid recording raw ticket text by default. Redact sensitive values from exceptions and traces.

Attach run/model versions to metrics so performance changes can be traced to a deployment. Alert thresholds and monitoring stack are **TBD**.

## 3. Load and cost testing

Use Locust or an equivalent load test with synthetic requests. Report p50/p95 end-to-end latency and throughput under the agreed request-size/concurrency profile. Test cold start, steady state, overloaded service, timeout, malformed output, and fallback unavailable.

Calculate:

- **GPU cost / 1K** = GPU hourly price ÷ measured tickets per hour × 1,000.
- **API cost / 1K** = measured input/output token usage × provider prices in effect on the report date, including fallback calls.

State utilization, idle time, retries, and fallback rate; a bare throughput-derived number is not comparable across deployments.

## 4. Deployment and release

Initial development can use a documented notebook/GPU environment (Colab or Kaggle are options in the brief). Production hosting, GPU type, container/orchestration, region, autoscaling, and availability target are not selected.

Release checklist: schema/catalog compatibility; model checksum/license; golden and safety suite; latency/cost report; configuration/secrets review; readiness checks; rollback artifact; and owner approval. Do not expose an unauthenticated service publicly.

## 5. Open operating policies

Set request timeout, retry count, rate limit, body-size limit, health-check behavior, retention, API authentication, fallback provider, confidence calibration/threshold, human-review integration, availability objective, and deployment owner before production implementation.
