---
name: multi-agent-handoff
description: >-
  Designs specialist agent boundaries and structured inter-agent handoff
  contracts that transfer verified facts, evidence, uncertainties, and next
  actions without dropping user updates. Use when coordinating specialist agents,
  debugging delegation failures, or replacing free-form chat forwarding between
  agents. Don't use for single-agent tasks or single-tool schema design (use
  tool-engineering instead).
---

# Multi-Agent Handoff

Split work across multiple agents only along stable responsibility boundaries, and pass structured handoff payloads instead of raw conversation transcripts.

## Activation Criteria
- Designing a coordinator-specialist team or multi-agent delegation flow.
- Defining JSON handoff payloads between specialist agents.
- Debugging lost context, dropped user updates, or misrouted delegation between agents.
- Evaluating whether a task actually justifies specialist agents versus one agent.

## When Not to Use
- Tasks solvable cleanly by a single agent with narrow tools (use `agent-architecture` first to verify whether multiple agents are even warranted).
- Human-facing pull request reviews (use `independent-review`).
- Low-level tool schema design (use `tool-engineering`).

## Required Inputs
- Candidate specialist roles with their distinct instructions, tools, and completion criteria.
- Task lifecycle and points where ownership transfers between agents.
- Sources of truth for facts, user updates, and external evidence IDs.

## Procedure
1. **Validate specialist boundaries**: Confirm each specialist owns a distinct, stable combination of instructions, tools, context, and completion criteria. Merge overlapping roles that add handoff overhead without isolation benefits.
2. **Define a strict handoff contract**: Use a typed JSON envelope containing `task_id`, `from`, `to`, `status`, `facts`, `evidence`, `uncertainties`, `user_updates`, and `requested_next_action` (see [references/handoff-schema.json](./references/handoff-schema.json)).
3. **Preserve provenance and user updates**: Separate confirmed tool facts (linked to evidence IDs) from inferences/uncertainties, and carry forward any mid-flight user constraint changes explicitly.
4. **Validate handoffs at the boundary**: Reject malformed, schema-invalid, or unauthorized handoffs in application code before invoking the receiving specialist.
5. **Bound delegation depth and cost**: Enforce max handoff hops and shared budget limits across the entire multi-agent run to prevent ping-pong loops between specialists.
6. **Evaluate delegation and transfer separately**: Measure both (a) routing accuracy (right specialist selected) and (b) state fidelity (facts and user updates preserved intact).

## Constraints and Guardrails
- Do not pass an entire raw chat history when a structured handoff payload suffices.
- Do not allow circular or unbounded agent-to-agent delegation.
- Specialists do not need different underlying models; specialization comes from scoped instructions, tools, and context.

## Acceptance Criteria
- Every specialist has non-overlapping responsibilities, scoped tools, and explicit completion criteria.
- All inter-agent transfers conform to a validated JSON schema with provenance and uncertainties.
- Multi-agent hop count and aggregate cost/latency budgets are enforced in code.

## Validation
- Validate sample handoff payloads against [references/handoff-schema.json](./references/handoff-schema.json).
- Run multi-turn eval cases where user requirements change mid-task and verify the receiving specialist acts on the updated constraints without repeating already-completed work.
- Test misrouted/ambiguous requests to verify safe escalation rather than specialist ping-pong.

## Stopping Conditions
- Stop when handoff schemas, boundary validators, delegation hop caps, and transfer eval cases pass.
- Stop and consolidate into a single agent if specialists share the same tools and context with no measurable reliability gain.

## Common Failure Modes
- **Telephone game**: Free-form text summaries dropping IDs, exact numbers, or late user corrections.
- **Role overlap and ping-pong**: Two specialists bouncing ambiguous tasks back and forth without a hop cap.
- **Unjustified specialization**: Splitting one workflow across many agents, multiplying latency, cost, and failure modes.
- **Unverified claims crossing boundaries**: Downstream specialist trusting an upstream agent's inference as confirmed fact because `facts` and `uncertainties` were conflated.

## Supporting References
- [Structured Handoff JSON Schema](./references/handoff-schema.json)
