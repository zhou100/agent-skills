# Canonical Graph Patterns

## 1. Minimal Hybrid Graph
Keep data loading and validation in deterministic nodes; isolate reasoning in one bounded node.

```text
START
  -> load_facts()        [deterministic code]
  -> reason_step()       [model node]
  -> validate_output()   [deterministic code]
  -> END
```

## 2. Parallel Fan-Out / Fan-In
Only fan out genuinely independent reads or research tasks. Join into a typed state object with explicit handling for timeouts or missing branches.

```text
                    +-> fetch_primary_record --+
START -> fanout ----+-> fetch_billing_state ---+-> typed_join -> policy_check
                    +-> fetch_audit_history ---+
```

## 3. Deterministic vs. Model Routing

Prefer deterministic routing whenever signals exist in structured state:

```python
def route_case(state) -> str:
    if state.missing_fields:
        return "request_information"
    if state.requires_exception:
        return "human_review"
    if state.eligible:
        return "execute_action"
    return "reject"
```

If open-ended text requires model routing:
1. Constrain model output to a JSON enum of allowed route labels.
2. Validate the returned route against an explicit `ALLOWED_ROUTES` set in application code.
3. Route invalid or low-confidence classifications to a safe fallback (`human_review` or `clarify`).

## 4. Durable Human-in-the-Loop Gate
Never rely on prompt instructions to pause execution. Persist workflow state and yield control at the application boundary.

```text
proposed_action
  -> risk_check
       |-- [low risk]  -> execute_action -> audit_log -> END
       |-- [high risk] -> persist_state(WAITING_FOR_APPROVAL) -> yield
                             ... external approval/rejection event ...
                             -> resume(event) -> validate_approver
                                  |-- [approved] -> execute_action -> audit_log -> END
                                  |-- [rejected] -> record_rejection -> END
```
