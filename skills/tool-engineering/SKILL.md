---
name: tool-engineering
description: >-
  Designs, audits, and hardens agent tool interfaces, JSON schemas, read/write
  separation, idempotency, least-privilege authorization, and structured error
  contracts. Use when creating new agent tools, MCP server tools, function-calling
  schemas, or fixing unsafe/overly broad tools. Don't use for general REST API
  design unrelated to agent consumption or multi-step workflow orchestration
  (use graph-engineering instead).
---

# Tool Engineering

Treat every tool as a narrow, auditable contract between a reasoning model and external state—always narrower than the underlying service API.

## Activation Criteria
- Creating or refactoring tools/functions exposed to an AI agent or MCP server.
- Separating read operations from side-effecting write operations.
- Hardening tool input schemas, output structures, timeouts, idempotency, or authorization.
- Debugging tool-call ambiguity, malformed arguments, or duplicate side effects.

## When Not to Use
- Designing agent topology or orchestration graphs (use `agent-architecture` or `graph-engineering`).
- Writing internal utility functions not exposed to a model.
- Designing end-to-end eval suites (use `agent-evaluation`).

## Required Inputs
- Target capability and underlying service/API behavior.
- Data sensitivity, permission model, and side-effect classification (read-only vs. reversible write vs. irreversible mutation).
- Failure modes and retry/timeout characteristics of the downstream dependency.

## Procedure
1. **Decompose broad capabilities into narrow single-purpose tools**: Replace generic verbs (e.g., `manage_order(action, options)`) with explicit operations (`get_order`, `check_eligibility`, `preview_change`, `execute_change`).
2. **Classify side effects explicitly**: Separate read-only queries from mutating tools; mark irreversible or high-impact tools as requiring precondition tokens and confirmation.
3. **Define strict input and output schemas**:
   - Require explicit types, bounds, enums, and `additionalProperties: false` where supported.
   - Return structured JSON payloads with explicit status, trace ID, and typed error codes (retryable vs. terminal vs. validation vs. authorization).
4. **Move exact logic inside the tool**: Perform exact calculations, eligibility checks, and server-side authorization inside deterministic code—never trust model-computed amounts or self-asserted permissions.
5. **Add operational safeguards**: Enforce timeouts, idempotency keys on mutating calls, rate/size limits on outputs, and redaction of secrets before returning or logging.
6. **Review against the contract checklist**: Verify every requirement in [references/tool-contract-checklist.md](./references/tool-contract-checklist.md).

## Constraints and Guardrails
- Never expose raw credentials, unrestricted shell/SQL primitives, or wildcard admin endpoints when a narrow domain tool suffices.
- Never allow a mutating tool to report success unless the underlying state change was confirmed.
- Keep tool descriptions concise and unambiguous so they do not bloat the customization token budget.

## Acceptance Criteria
- Each tool has one clear responsibility and strict schema validation.
- Read and write operations are cleanly separated.
- Mutating tools enforce idempotency, server-side authorization, timeouts, and structured audit fields (trace ID).
- Error responses distinguish validation, permission, transient, and terminal failures cleanly.

## Validation
- Run schema validation tests with valid inputs, missing required fields, extra unknown fields, and boundary values.
- Test idempotency by replaying identical mutating calls with the same idempotency key and verifying no duplicate side effect occurs.
- Test authorization failure paths and timeout behavior using mocks or a sandbox.

## Stopping Conditions
- Stop when all tool contracts pass schema, idempotency, authorization, and error-handling tests.
- Stop and escalate if the downstream service lacks idempotency or safe preview/rollback semantics for an irreversible operation.

## Common Failure Modes
- **Swiss-army-knife tools**: Single overloaded tools with untyped `options` bags that cause frequent argument errors.
- **Model-side math or policy checks**: Asking the model to compute totals or verify its own permissions instead of enforcing them in code.
- **Missing idempotency keys**: Network retries or agent loops triggering duplicate charges, tickets, or mutations.
- **Unbounded raw outputs**: Dumping huge unstructured payloads or unredacted secrets into the model context.

## Supporting References
- [Tool Contract Checklist & Schema Example](./references/tool-contract-checklist.md)
