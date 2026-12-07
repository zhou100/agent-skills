# Architecture Decision Matrix & Layer Blueprint

## Responsibility Allocation

| Work Type | Recommended Implementation |
| --- | --- |
| Exact rules, arithmetic, schemas, permissions | Deterministic function or service |
| Ambiguous interpretation or synthesis | Reasoning model call |
| Mandatory step order, approvals, policy gates | Explicit workflow or graph |
| Iterative refinement against an objective check | Bounded loop with external evaluator |
| Irreversible or external mutation | Precondition validation + confirmation + audit log |

## Architecture Comparison

| Architecture | Best Fit | Main Strength | Main Risk |
| --- | --- | --- | --- |
| Single agent | Small scope, 2–5 tools, adaptive order | Simple, fast to ship | Loses control as complexity grows |
| Sequential workflow | Fixed, predictable step order | Deterministic, easy to test | Inflexible on edge cases |
| Parallel workflow | Truly independent reads/subtasks | Lower latency | Higher cost, fan-in merge complexity |
| Specialist team | Stable, independent domains & toolsets | Isolated context and permissions | Delegation and handoff loss |
| Graph workflow | Mandatory steps, branches, approvals, pauses | High control and auditability | Higher engineering overhead |
| Dynamic graph | Workflow topology depends on runtime input | Adaptive | Harder to bound and test |

## Escalation Decision Tree

1. **Can one model with 2–5 narrow tools solve the task reliably?** -> Start with a single agent.
2. **Are steps always fixed with no branching?** -> Use a sequential workflow.
3. **Are independent read/research tasks bottlenecking latency?** -> Fan out in parallel with a typed join/synthesis node.
4. **Are there mandatory steps, financial/policy checks, or human pause/resume gates?** -> Enforce them in a graph with deterministic nodes.
5. **Are there stable, distinct areas of responsibility with separate tools and completion criteria?** -> Introduce specialist agents with structured handoffs.
6. **Must work iterate until an objective standard passes?** -> Place a bounded loop inside the relevant stage with an external evaluator.

## Phased Delivery Roadmap

1. **Phase 1 (Baseline)**: Single agent, 2–5 read-only tools, strict schemas, tracing, budgets, 20–30 eval cases.
2. **Phase 2 (Safe Actions)**: Split read/write tools, idempotency keys, server-side policy checks, confirmation, audit log, mock evals.
3. **Phase 3 (Workflow Control)**: Typed state, deterministic policy nodes, routing, persistence/resume, human approval, parallel reads.
4. **Phase 4 (Specialization)**: Split specialists only on stable boundaries, structured handoffs, multi-agent cost controls.
5. **Phase 5 (Memory)**: Separate session state, structured facts, semantic memory with provenance, async extraction.
6. **Phase 6 (Production Hardening)**: Deterministic CI gates, independent reviewer, canary rollout, regression cases from incidents.
