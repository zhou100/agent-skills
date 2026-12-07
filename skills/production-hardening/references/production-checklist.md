# Production Readiness & Observability Checklist

## Ordered CI/CD Gate Pipeline

```text
format
  -> lint
  -> typecheck
  -> unit tests
  -> integration tests
  -> secret scan
  -> dependency scan
  -> policy checks
  -> agent evals
  -> independent semantic review
  -> human approval
  -> canary deploy (with verified rollback)
```

## Minimum Observability Trace Events

- `run_started`
- `context_loaded`
- `model_called`
- `tool_requested`
- `tool_validated`
- `tool_completed`
- `route_selected`
- `approval_requested`
- `approval_received`
- `memory_written`
- `evaluation_completed`
- `run_completed` / `run_failed` / `run_escalated`

Each event should attach (with sensitive values redacted): `run_id`, `trace_id`, `user_id`, timestamp, latency, model/prompt/tool versions, tool name + filtered args, token usage & cost, validation outcome, graph transition, and stop reason.

## Readiness Sign-Off Checklist

### Architecture & Control
- [ ] Every model call has a documented reason deterministic code cannot replace.
- [ ] Exact rules and mandatory sequences are enforced in code/workflows.
- [ ] Parallel branches are strictly independent.

### Tools, Security & Gate Integrity
- [ ] Tool inputs and outputs enforce strict schemas.
- [ ] Read and write tools are separated; side effects require confirmation and idempotency.
- [ ] Server-side authorization runs on every tool call.
- [ ] Secrets are excluded from model context, git history, and logs.
- [ ] Gate configs, tests, and eval rubrics are protected from unauthorized agent modification.

### Loops & Resource Bounds
- [ ] Iteration, duration, token, and cost budgets are enforced in code.
- [ ] Repeated failures halt and escalate to a human.

### Memory & Provenance (if applicable)
- [ ] Session state, structured facts, semantic memory, and raw artifacts are separated.
- [ ] Memories store provenance, confidence, sensitivity, and TTL; users can inspect/delete them.

### Evals, Rollout & Operations
- [ ] Outcome and trajectory evals pass release gates across repeated runs.
- [ ] Canary rollout, live alerts (pass rate, p95 latency, cost), and rollback are tested.
- [ ] Process exists to convert every production incident into a permanent regression case.
