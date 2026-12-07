---
name: graph-engineering
description: >-
  Designs and implements explicit workflow graphs with typed state, deterministic
  policy/routing nodes, parallel fan-out/fan-in branches, and persistent
  human-in-the-loop pause/resume gates. Use when an agent workflow requires
  mandatory step ordering, branching, approvals, or auditable execution paths.
  Don't use for simple bug fixes, single-agent tasks with 2-5 tools, or purely
  iterative retry loops (use loop-engineering instead).
---

# Graph Engineering

Use explicit state graphs only when workflow control, mandatory ordering, parallel fan-out/fan-in, or persistent human pause/resume cannot be guaranteed reliably by a simple agent or linear script.

## Activation Criteria
- Workflows with mandatory policy/compliance steps that cannot be skipped.
- Complex branching, conditional routing, or parallel independent data retrieval with typed joins.
- Human-in-the-loop approval gates requiring durable state persistence and resume.
- Audit requirements demanding an explicit, inspectable execution path.

## When Not to Use
- Simple bug fixes, routine feature edits, or tasks solvable by one agent with 2–5 tools.
- Fixed linear pipelines with no branching or pause/resume (a plain sequential function suffices).
- Single-stage iterative refinement against a checkable metric (use `loop-engineering`).

## Required Inputs
- Required steps, invariants, and ordering dependencies.
- Typed state fields read and written by each stage.
- Branching rules (closed-set structured signals vs. open-ended classification).
- Human approval triggers, timeout policies, and persistence requirements.

## Procedure
1. **Confirm a graph is justified**: Verify at least one graph trigger applies (mandatory steps, data dependencies, parallel branches, durable pauses, or path auditability). If not, downgrade to a simpler architecture.
2. **Define typed workflow state**: Create an explicit schema for state flowing across nodes—avoid untyped global dictionaries or passing raw chat transcripts as state.
3. **Design nodes with clear types**: Classify each node as deterministic code (data load, validation, policy check), model reasoning, tool execution, or wait/approval state.
4. **Implement routing safely**:
   - Use deterministic code for closed-set structured conditions.
   - When using a model to route open-ended input, validate the selected route against a strict allowlist before transitioning.
5. **Isolate parallel fan-out/fan-in**: Run only genuinely independent reads/tasks concurrently; join into a typed object with explicit partial-failure handling.
6. **Implement durable human-in-the-loop gates**: Persist state and halt execution at the application layer (`WAITING_FOR_APPROVAL`), resuming via an explicit validated event—never simulate waiting via prompt text.
7. **Consult [references/graph-patterns.md](./references/graph-patterns.md)** for canonical minimal, fan-out/fan-in, routing, and approval patterns.

## Constraints and Guardrails
- Never embed mandatory policy checks solely inside a model node; enforce them in dedicated deterministic nodes.
- Never parallelize nodes that share mutable state or depend on each other's output.
- Every cycle or retry edge inside a graph must enforce explicit bounds (see `loop-engineering`).
- Validate every edge transition and record node transitions in structured traces.

## Acceptance Criteria
- Every node, edge, and typed state field is explicitly defined.
- Deterministic routing is used wherever structured signals exist; model-selected routes are allowlist-validated.
- Human approval states persist and resume cleanly across process boundaries.
- Every terminal path (`completed`, `rejected`, `escalated`, `failed`) is explicit and reachable.

## Validation
- Unit-test deterministic routing and policy nodes across all branch conditions.
- Integration-test graph traversal for happy path, missing-data path, policy-rejection path, parallel partial-failure path, and pause/resume approval path.
- Verify no unreachable nodes or unbounded cycles exist in the graph topology.

## Stopping Conditions
- Stop when the graph topology, state schema, routing logic, and pause/resume tests pass.
- Stop and simplify if the resulting graph has only linear deterministic calls without branching or pauses.

## Common Failure Modes
- **Graph theater**: Building a graph framework for a task a 30-line function or single agent handles better.
- **Prompt-simulated approval**: Telling the model "ask the user and wait" without halting execution in application state.
- **Unvalidated dynamic routing**: Letting a model output arbitrary next-node names without allowlist validation.
- **Implicit shared state**: Nodes mutating opaque blobs, making replay and debugging impossible.

## Supporting References
- [Canonical Graph Patterns](./references/graph-patterns.md)
