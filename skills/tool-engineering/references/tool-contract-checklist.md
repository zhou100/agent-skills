# Tool Contract Checklist & Schema Example

## Contract Checklist

Every agent-facing tool should satisfy:
- [ ] **Single responsibility**: One cohesive action; no overloaded `action` dispatchers.
- [ ] **Strict input schema**: Required fields, primitive types, value bounds, `additionalProperties: false`.
- [ ] **Structured output**: Deterministic JSON fields rather than unstructured prose.
- [ ] **Explicit error taxonomy**: Machine-readable error codes (`validation_error`, `unauthorized`, `not_found`, `conflict`, `rate_limited`, `timeout`, `internal_error`) plus `retryable: boolean`.
- [ ] **Read vs. side-effect separation**: Mutating tools explicitly marked and separated from reads.
- [ ] **Idempotency**: Write tools accept an `idempotency_key` (or are naturally idempotent) and deduplicate retries.
- [ ] **Server-side authorization**: Caller identity and scopes verified outside model control on every call.
- [ ] **Precondition enforcement**: High-risk writes require server-issued precondition/eligibility tokens rather than trusting model claims.
- [ ] **Timeouts and payload caps**: Bounded execution time and bounded response size.
- [ ] **Traceability & redaction**: Emits `trace_id`; strips secrets and unredacted sensitive fields before returning or logging.

## Narrow Tool Decomposition Example

Avoid:
```text
manage_order(order_id, action, options)
```

Prefer:
```text
get_order(order_id)
check_refund_eligibility(order_id)
preview_refund(order_id, amount)
create_refund(order_id, amount, eligibility_token, idempotency_key)
```

## Example Mutating Tool Contract

```json
{
  "name": "create_refund",
  "description": "Creates a refund after eligibility has been verified server-side.",
  "input_schema": {
    "type": "object",
    "required": ["order_id", "amount", "eligibility_token", "idempotency_key"],
    "properties": {
      "order_id": { "type": "string", "minLength": 1 },
      "amount": { "type": "number", "minimum": 0 },
      "eligibility_token": { "type": "string", "minLength": 1 },
      "idempotency_key": { "type": "string", "minLength": 1 }
    },
    "additionalProperties": false
  },
  "side_effect": true,
  "requires_confirmation": true,
  "timeout_ms": 10000
}
```
