---
name: production-hardening
description: >-
  Prepares AI agent systems for production release with deterministic CI/CD
  gates, anti-test-gaming controls, structured observability traces, secret
  redaction, canary rollout/rollback plans, and incident-to-regression feedback
  loops. Use when preparing a production agent release, hardening security and
  observability, or conducting a pre-launch readiness audit. Don't use for early
  local prototyping, simple bug fixes, or designing single-agent architecture
  from scratch (use agent-architecture instead).
---

# Production Hardening

Wrap an agent system in deterministic delivery gates, full redacted observability, protected test boundaries, and safe rollout/rollback mechanisms before serving production traffic.

## Activation Criteria
- Preparing an AI agent or agentic workflow for staging or production release (often paired with `agent-evaluation`).
- Designing CI/CD gates, observability event schemas, or security/redaction controls for agents.
- Hardening an existing production agent after an incident, cost spike, or regression.

## When Not to Use
- Early throwaway prototypes or local exploratory spikes.
- Routine feature implementation or isolated bug fixes that do not touch release, security, or telemetry controls.
- Initial system topology choice (use `agent-architecture`).

## Required Inputs
- Target agent architecture, tools, external dependencies, and blast radius.
- Existing CI/CD pipeline, logging/tracing stack, and deployment mechanism.
- Operational SLOs: pass rate, p95 latency, cost ceiling, and incident response process.

## Procedure
1. **Enforce ordered deterministic CI/CD gates**: Run cheap objective checks before semantic critique or deployment (`format -> lint -> typecheck -> unit tests -> integration tests -> secret scan -> dependency scan -> policy checks -> agent evals -> independent review -> human approval -> deploy`).
2. **Prevent test and gate gaming**:
   - Keep gate configs, linters, and eval rubrics outside the acting agent's write scope.
   - Require new bug-fix tests to fail on the old implementation first; block unexpected skips, weakened assertions, disabled linters, or coverage drops.
   - Require lock files and dependency vulnerability scanning.
3. **Instrument structured observability traces**: Record the minimum lifecycle events (`run_started` through `run_completed/failed/escalated`) with `run_id`, `trace_id`, `user_id`, latency, model/prompt/tool versions, safely redacted tool arguments, token/cost metrics, graph transitions, and stop reason.
4. **Verify security and secret boundaries**: Confirm server-side authorization on every tool, strict path/tool allowlists, secret unavailability to the model, and automated redaction before logging.
5. **Establish rollout, monitoring, and rollback**: Configure canary rollout, live alerts on pass rate/error rate/p95 latency/cost spikes, and a tested rollback path pinned to immutable revisions.
6. **Close the incident feedback loop**: Convert every production incident or regression into a permanent automated regression case.
7. **Audit against [references/production-checklist.md](./references/production-checklist.md)** before sign-off.

## Constraints and Guardrails
- Never deploy an agent directly from unreviewed configuration or prompt changes.
- Never allow secrets or unredacted sensitive user data into traces, logs, or eval fixtures.
- Never bypass failing deterministic gates with manual overrides without documented incident approval.

## Acceptance Criteria
- All applicable items in [references/production-checklist.md](./references/production-checklist.md) pass with concrete evidence (or have documented, approved exceptions).
- Structured trace events emit all required metadata with verified secret redaction.
- CI gates, anti-gaming protections, canary rollout, and rollback are verified end-to-end.

## Validation
- Trigger a dry-run CI build with a synthetic secret, a weakened assertion, and a failing eval case—confirm all three are blocked.
- Execute a trace inspection on a test run to verify version tagging, latency/cost recording, and secret redaction.
- Verify the rollback command restores the previous known-good revision cleanly.

## Stopping Conditions
- Stop when the production checklist, trace verification, gate enforcement, and rollback rehearsal all pass.
- Stop and block release if any critical gate fails, side-effect safety is unverified, or rollback cannot be demonstrated.

## Common Failure Modes
- **Agent-editable gates**: Letting an autonomous agent modify CI config or relax tests to turn builds green.
- **Unversioned prompts/tools**: Inability to correlate quality or cost regressions to the exact prompt, model, or tool revision.
- **Secret leakage in traces**: Logging raw headers, bearer tokens, or full tool payloads during debugging.
- **No incident regression loop**: Fixing production failures ad hoc without adding permanent eval cases, allowing repeat outages.

## Supporting References
- [Production Readiness & Observability Checklist](./references/production-checklist.md)
