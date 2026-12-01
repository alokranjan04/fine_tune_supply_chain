# API Contract

**Status:** Proposed v1 contract; implementation/runtime choice is not yet fixed.

## 1. Classification

`POST /v1/tickets/classify` accepts UTF-8 JSON:

```json
{
  "ticket_id": "optional-client-reference",
  "text": "The shipment for order SO-10482 is two days late. SKU-208 is needed today."
}
```

- `text` is required, non-empty after trimming, and contains the ticket to classify.
- `ticket_id` is optional and is for caller correlation only; it is not a model feature unless a future version explicitly defines otherwise.
- Content type is `application/json`.
- Request size and text-length limits are **TBD** and must be enforced before inference.

On success, return `200 OK`, `Content-Type: application/json`, and the exact six-field object in [Data and Output Contract](data-and-output-contract.md). Never return a successful HTTP status with malformed, partial, or unvalidated model output.

## 2. Errors

Errors use an envelope distinct from the classification schema:

```json
{
  "error": {
    "code": "invalid_request",
    "message": "text must be a non-empty string",
    "request_id": "server-generated-correlation-id"
  }
}
```

| Status | Code | Meaning |
|---|---|---|
| `400` | `invalid_request` | Invalid JSON, missing/invalid `text`, or request violates the agreed input constraints |
| `413` | `request_too_large` | Request exceeds the configured body limit |
| `429` | `rate_limited` | Caller exceeded an agreed rate limit |
| `503` | `temporarily_unavailable` | Model and permitted fallback paths are unavailable |
| `504` | `inference_timeout` | Inference exceeded the configured request deadline |
| `500` | `internal_error` | Unexpected server failure; no sensitive exception detail is exposed |

Error naming and whether malformed model output is exposed as `500` or `503` are implementation decisions, but errors must remain explicit and must not be replaced by a success-shaped fallback.

## 3. Escalation and fallback

The response schema has no confidence field. Confidence, if used, is an internal routing signal with a calibrated threshold defined by evaluation and recorded in the serving configuration; it is not a probability guarantee. If `needs_human=true`, return that signal to the caller. Whether this also triggers a frontier-model fallback is **TBD**: a second model cannot substitute for an actual human review.

When enabled, fallback must be explicitly configured, bounded by timeout/cost controls, and validated against the same output schema. If fallback is unavailable or returns invalid data, return a documented error or an escalation response agreed by product; never silently claim a successful model result.

## 4. Health and operational endpoints

Proposed endpoints:

- `GET /health/live`: process is running; does not depend on model availability.
- `GET /health/ready`: reports readiness only when required serving dependencies are usable.

Authentication, authorization, rate limiting, request-ID header conventions, health detail exposure, and API hosting are **TBD** and must be decided before exposing the service beyond a trusted local environment.

## 5. Compatibility

`/v1` is the compatibility boundary. Adding/removing output fields, changing null semantics, or changing intent definitions requires a versioned contract change and re-evaluation. Clients should treat unknown error codes as failures and must not assume confidence is present.
