---
name: agent-architecture
description: >-
  Selects and designs the minimal viable architecture for an AI agent system
  (single agent, sequential workflow, parallel workflow, specialist team, or
  graph) and defines the Learn/Guard/Review/Score layers around the model. Use
  when designing a new agent system, refactoring an overly complex agent, or
  choosing between single-agent, workflow, and multi-agent architectures. Don't
  use for routine application code changes, simple bug fixes, or detailed
  single-tool schema design (use tool-engineering instead).
---

# Agent Architecture

Design an agent as a software system around a reasoning model (`Model + Tools + State + Control flow + Guardrails + Evals`), starting with the simplest architecture that satisfies measurable requirements.

## Activation Criteria
- Designing a new AI agent, assistant, or automated workflow system.
- Deciding between a single agent, sequential/parallel pipeline, specialist team, or state graph.
- Partitioning responsibilities between deterministic code and model reasoning.
- Refactoring a fragile mega-prompt or over-engineered multi-agent setup.

## When Not to Use
- Routine feature coding or bug fixes inside an existing non-agent codebase.
- Implementing a single tool schema (use `tool-engineering`), tuning a retry loop (use `loop-engineering`), or designing storage tiers (use `memory-design`).
- Purely deterministic pipelines where no model reasoning under uncertainty is needed.

## Required Inputs
- Problem statement, target users/events, and expected outputs.
- Risk profile: side effects, financial/policy constraints, approval requirements.
- Operational constraints: latency, budget, throughput, and existing infrastructure.

## Procedure
1. **Separate deterministic work from reasoning**: Map every sub-task to code (exact arithmetic, schemas, permissions, required sequencing) or model reasoning (ambiguous interpretation, synthesis, unstructured routing).
2. **Apply the architecture decision tree**: Walk [references/decision-matrix.md](./references/decision-matrix.md) in order—start with a single agent and 2–5 tools, escalating to workflows, specialist teams, or graphs only when a concrete trigger is present.
3. **Define the four layers around the model**:
   - **Learn**: Bounded, current context (domain map, task state, on-demand skills, verified facts).
   - **Guard**: Deterministic controls (input/output schemas, authz, tool allowlists, budgets, tests/linters).
   - **Review**: Independent critique in a fresh context or human approval for high-risk actions.
   - **Score**: Outcome and trajectory evaluations across representative and edge cases.
4. **Specify system boundaries and state ownership**: Define what persists across steps, where external side effects happen, and how failures escalate.
5. **Document trade-offs and phased rollout**: Prefer phased delivery (baseline read-only agent -> safe writes -> workflow control -> specialization -> hardening).

## Constraints and Guardrails
- Keep the architecture model-agnostic; do not couple control flow to a single model identifier.
- Never justify adding extra agents or a graph solely to make a system "more agentic."
- Every model call must have an explicit reason that deterministic code cannot reliably handle.
- Enforce permissions, validations, and approval pauses in application code, not prompt text.

## Acceptance Criteria
- Architecture choice is explicitly justified against simpler alternatives.
- Deterministic vs. model responsibilities are cleanly partitioned.
- All four wrapper layers (Learn, Guard, Review, Score) are addressed proportionally to risk.
- System interfaces, state boundaries, failure handling, and cost/latency risks are documented.

## Validation
- Walkthrough the decision tree in [references/decision-matrix.md](./references/decision-matrix.md) against at least one happy path, one failure path, and one high-risk/approval path.
- Verify no mandatory policy check or exact calculation relies purely on prompt compliance.

## Stopping Conditions
- Stop once the architecture specification satisfies all acceptance criteria and open trade-offs are recorded for stakeholder sign-off.
- Stop and request clarification if risk tolerance, side-effect boundaries, or latency/cost budgets are undefined.

## Common Failure Modes
- **Mega-prompt syndrome**: Cramming policies, domain manuals, and sequencing into one prompt instead of code + progressive disclosure.
- **Premature multi-agent sprawl**: Splitting into multiple agents before stable, distinct tool/context boundaries exist.
- **Parallelizing dependent steps**: Introducing race conditions or inconsistent state merges.
- **Missing deterministic router**: Paying model latency/cost to route closed-set structured signals.

## Supporting References
- [Architecture Decision Matrix & Layer Blueprint](./references/decision-matrix.md)
