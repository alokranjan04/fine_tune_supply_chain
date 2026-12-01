# Data and Output Contract

**Status:** Phase 1 contract and Phase 2 labeling rules approved; the initial dataset has not passed human review and is not training-ready. Canonical machine-readable files: [intent catalog](../../configs/intents.yaml) and [strict output schema](../../configs/output.schema.json).

## 1. Intent catalog

The brief requires 19 business intents plus `other`, but names only eight business-intent examples. The full catalog is approved for Phase 1. The operational overlap, priority, and escalation rules are recorded in the [labeling guide](labeling-guide.md). The initial generated examples have model-based audit flags but no human quality review; they must be adjudicated and corrected before training.

| Intent | Proposed meaning |
|---|---|
| `order_status` | General order processing/status question not specifically about transport tracking |
| `delivery_delay` | Shipment or delivery is late, missed, or at risk of being late |
| `stock_shortage` | Requested product is unavailable or quantity is insufficient |
| `invoice_mismatch` | Invoice amount, line, tax, or reference conflicts with the expected order/receipt |
| `price_query` | Question about an existing price, charge, or price condition |
| `return_request` | Request to return goods or start a return process |
| `sap_error` | SAP/ERP error message or failed ERP operation |
| `master_data_change` | Request to create or change a customer, supplier, product, or other master record |
| `purchase_order_change` | Request to change purchase-order details, distinct from cancellation |
| `shipment_tracking` | Request for carrier, tracking number, or current transport location |
| `address_change` | Request to change a delivery or billing address |
| `order_cancellation` | Request to cancel an order or order line |
| `goods_receipt` | Question or issue about recording/confirming receipt of goods |
| `payment_status` | Question about payment, remittance, or settlement status |
| `product_availability` | Availability or replenishment question without a specific confirmed shortage |
| `quotation_request` | Request for a quote or a new price proposal |
| `supplier_issue` | Supplier-side issue not better represented by another intent |
| `damaged_goods` | Goods arrived damaged or unusable |
| `document_request` | Request for a business document such as a delivery note or invoice copy |
| `other` | In-scope ticket that does not fit an approved intent |

Use one primary intent based on the main requested action. Approved overlap rules for `order_status`/`shipment_tracking`/`delivery_delay`, `stock_shortage`/`product_availability`, and other key distinctions are in the [labeling guide](labeling-guide.md). Its examples are guidance, not a substitute for reviewing the generated dataset. `other` is a valid class, not an error bucket for annotators to avoid.

## 2. Successful result schema

The successful classification object has exactly these keys:

```json
{
  "intent": "delivery_delay",
  "order_no": "SO-10482",
  "plant": null,
  "sku": "SKU-208",
  "priority": "high",
  "needs_human": false
}
```

| Field | Type and rule |
|---|---|
| `intent` | String; one approved catalog value (20 values including `other`) |
| `order_no` | String or JSON `null`; preserve the ticket's identifier text, do not fabricate one |
| `plant` | String or JSON `null`; preserve the stated plant/site identifier |
| `sku` | String or JSON `null`; preserve the stated SKU/product code |
| `priority` | Exactly `low`, `med`, or `high`; assign using the reviewed policy |
| `needs_human` | JSON boolean; `true` for ambiguity, unsupported/unsafe cases, or configured escalation |

Missing/uncertain identifiers are `null`; the model must not infer them from general knowledge. The model/API must not add confidence, rationale, or free-text fields to this successful object. If a caller needs transport metadata, use HTTP headers or a separately versioned wrapper contract.

## 3. Approved annotation policy

1. Select one primary intent based on the ticket's main requested action. If two intents remain materially plausible and the main action is unclear, choose the best-supported intent and set `needs_human=true`.
2. Extract identifiers only when explicitly present and attributable to the relevant ticket. Do not normalize away meaningful characters; normalization rules for whitespace/case require confirmation.
3. Use `other` when no listed intent applies. Use `needs_human=true` when the ticket is ambiguous, has conflicting identifiers, asks for an unsupported action, or cannot be safely routed.
4. Priority is based on business impact, not forceful wording, using the approved definitions in the [labeling guide](labeling-guide.md). Review priority consistency when preparing the golden set.
5. Multi-issue, typos, varied tone, Hinglish, and noisy but fabricated SAP snippets should be represented. Keep examples realistic without copying real customer data.

## 4. Dataset records

Training/evaluation examples use chat messages compatible with the selected model's chat template:

```json
{
  "messages": [
    {"role": "system", "content": "<frozen task and safety instructions>"},
    {"role": "user", "content": "<fabricated ticket text>"},
    {"role": "assistant", "content": "{\"intent\":\"delivery_delay\",\"order_no\":\"SO-10482\",\"plant\":null,\"sku\":\"SKU-208\",\"priority\":\"high\",\"needs_human\":false}"}
  ]
}
```

The assistant content is serialized JSON with no markdown. The exact system prompt, serialization policy, and chat template are versioned with the dataset/model configuration. Training records also need provenance and split metadata outside the model conversation (source/run ID, label review status, deduplication cluster, and split); do not expose this metadata to the model.
