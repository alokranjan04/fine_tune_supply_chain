# Labeling Guide — Phase 2

**Status:** Boundary, priority, and escalation rules approved for Phase 2; revised generator is draft until its examples pass human review.

The intent names and output shape are approved. This guide records the approved operational rules for overlapping intents, ambiguous non-`other` tickets, and priority levels. All ticket text and identifiers below are fabricated; generated examples are not golden-set labels.

## 1. Intent boundary rules

| Distinction | Proposed rule |
|---|---|
| `order_status` vs `shipment_tracking` | Use `order_status` for order confirmation/processing. Use `shipment_tracking` when the request is specifically for carrier, tracking number, or current shipment location. |
| `shipment_tracking` vs `delivery_delay` | Use `delivery_delay` when lateness or a missed/at-risk delivery commitment is the main problem, even if the customer also asks where the shipment is. Use `shipment_tracking` for a routine location/status request without a late-delivery issue. |
| `stock_shortage` vs `product_availability` | Use `stock_shortage` for an identified order/request that cannot be fulfilled in the needed quantity. Use `product_availability` for a general or prospective availability question. |
| `invoice_mismatch` vs `price_query` | Use `invoice_mismatch` for a discrepancy on an issued invoice. Use `price_query` for a question about a price or charge without an asserted invoice discrepancy. |
| `purchase_order_change` vs `order_cancellation` | Use `order_cancellation` when the requested action is to cancel. Use `purchase_order_change` when changing terms/details while keeping the purchase order active. |
| Address changes vs other record changes | Use `address_change` for any delivery or billing address change, whether it belongs to an order or a customer record. Use `master_data_change` for other customer/supplier/product master-data changes and `purchase_order_change` for other PO terms. |

For multiple issues, label the main requested action. If two intents remain materially plausible and the ticket does not make the main action clear, choose the best-supported intent and set `needs_human=true`. If no listed intent applies, use `other`; do not use `other` merely to encode uncertainty.

## 2. Priority rules

Urgent wording alone must not increase priority. Use the business impact stated or clearly implied by the ticket:

- **`low`** — routine request with no material near-term disruption or deadline at risk.
- **`med`** — a near-term deadline or workflow is at risk, but the ticket does not describe an active major service/production interruption.
- **`high`** — an active or imminent material supply, production, or customer-service disruption is described.

If impact cannot be determined from the ticket, do not invent facts; set `needs_human=true` and use `med` until a reviewer establishes the impact. This is a conservative temporary routing priority, not a claim that the actual impact is medium.

Set `needs_human=true` for materially unresolved intent ambiguity, unsupported scope, conflicting key identifiers, or business impact that cannot be determined. A clear primary intent does not prevent escalation when impact or an identifier needs human review. Urgent words alone do not trigger escalation or increase priority.

## 3. Boundary examples

| Ticket (fabricated) | Proposed intent | Priority | `needs_human` | Reason |
|---|---|---|---|---|
| “Can you confirm whether order SO-TEST-101 has been processed? SKU-A7.” | `order_status` | `low` | `false` | Routine order processing question. |
| “Please share the carrier tracking number for SO-TEST-102; it is still within the promised delivery window.” | `shipment_tracking` | `low` | `false` | Tracking request without a delay. |
| “SO-TEST-103 was due yesterday and has not arrived. Can you check where it is?” | `delivery_delay` | `med` | `false` | Missed delivery commitment is the main issue. |
| “The line at Plant P-TEST-4 is stopped because the overdue shipment for SO-TEST-104 has not arrived.” | `delivery_delay` | `high` | `false` | Active production interruption is stated. |
| “We need 40 units of SKU-B9 for SO-TEST-105, but only 12 are available.” | `stock_shortage` | `med` | `false` | A specific requested quantity cannot be met. |
| “Could you tell me whether SKU-C3 is generally available next month?” | `product_availability` | `low` | `false` | Prospective availability question. |
| “Invoice INV-TEST-201 bills 120 units, but the receipt for PO-TEST-201 was 100.” | `invoice_mismatch` | `med` | `false` | Specific discrepancy on an issued invoice. |
| “Please confirm the unit price for SKU-D5 before we place an order.” | `price_query` | `low` | `false` | Price question, not an invoice dispute. |
| “For PO-TEST-301, change the requested delivery date to Friday; do not cancel the order.” | `purchase_order_change` | `med` | `false` | Change while keeping the order active. |
| “Please update the delivery address on PO-TEST-302 to the new receiving entrance.” | `address_change` | `med` | `false` | Address changes take precedence over the order-record context. |
| “Invoice INV-TEST-401 bills 120 units, but PO-TEST-401 lists 100; I cannot tell whether this affects the current shipment.” | `invoice_mismatch` | `med` | `true` | Clear intent, but impact is unknown; `med` is the temporary fallback. |
| “The delivery address for PO-TEST-402 is wrong; the ticket refers to both Plant P-TEST-4 and Plant P-TEST-9 as the destination.” | `address_change` | Based on stated impact | `true` | Conflicting destination identifiers require review; do not guess the plant. |
| “The invoice total is wrong and the shipment is late; both issues block today's close, and we cannot say which to handle first.” | Best-supported intent; `needs_human=true` | `high` | `true` | Co-equal issues with material impact; reviewer resolves priority of work. |
| “The ERP message says ‘posting period closed’ while attempting goods receipt for PO-TEST-401.” | `sap_error` | `med` | `false` | ERP error is the main reported issue. |
| “Our new warehouse needs guidance on the dock appointment check-in process for future inbound deliveries.” | `other` | `low` | `true` | In-scope supply-chain request not covered by the approved catalog; route for human handling. |

The ambiguous quota is a separate scenario group from `other`: ambiguous examples should still have a supported best-guess intent and set `needs_human=true`; `other` examples are out-of-catalog. An `other` result may also set `needs_human=true` because it is unsupported, but it does not count toward the separate ambiguous quota. Clear-intent standard examples may also need review for unknown impact or conflicting identifiers. The revised synthetic generator reserves 5% of standard tasks for these escalation reasons and uses a 70% low / 25% med / 5% high mix within `other`, with explicit impact evidence required for med/high. These are training-data design choices, not estimates of real ticket frequency.

## 4. Review checklist

- Review generated records for boundary and priority consistency; especially distinguish a threatened deadline from an active interruption.
- Confirm that multi-issue tickets follow the "main requested action" rule.
- Add at least one approved example for every intent and for each high-risk overlap before bulk generation.
