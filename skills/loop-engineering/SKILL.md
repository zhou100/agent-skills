---
name: loop-engineering
description: >-
  Designs, bounds, and debugs iterative agent loops (Plan-Act-Observe-Check-Improve)
  with strict iteration, duration, and token/cost budgets, external objective
  evaluators, repeated-failure stop rules, and human escalation. Use when
  building retry/refinement loops or fixing runaway, self-grading, or stalled
  agent loops. Don't use for one-shot tasks, fixed linear workflows, or
  multi-branch orchestration (use graph-engineering instead).
---

# Loop Engineering

Use iterative loops only for bounded, repetitive tasks whose completion can be checked objectively outside the acting agent's own reasoning context.

## Activation Criteria
- Fixing a runaway agent loop, infinite retry cycle, or runaway token/cost burn.
- Designing an iterative repair, code-fix, test-greening, or optimization loop.
- Adding stop rules, budgets, action allowlists, or escalation paths to an existing loop.
- Diagnosing stalled loops that repeat the same failing action without progress.

## When Not to Use
- Single-pass tasks that do not require iterative refinement.
- Multi-stage workflows with branching, approvals, or parallel phases (use `graph-engineering`, placing small bounded loops inside individual nodes only where needed).
- Open-ended creative work lacking any measurable stopping criterion.

## Required Inputs
- Concrete task scope and measurable objective success condition.
- Hard resource budgets: `max_iterations`, `max_duration`, and `max_tokens` or `max_cost`.
- Allowed action set (action allowlist) and side-effect restrictions.
- Independent verification mechanism (deterministic check or fresh-context evaluator).

## Procedure
1. **Define an objective completion check**: Express "done" as a verifiable predicate (passing tests, schema compliance, rubric threshold)—never a vague prompt like "make it better."
2. **Configure hard loop budgets in application code**: Enforce `max_iterations`, `max_duration`, and `max_tokens`/`max_cost` outside the model prompt.
3. **Restrict the action space**: Validate every proposed action against an explicit allowlist before execution.
4. **Separate execution from evaluation**: Evaluate each attempt's actual observation via deterministic checks or an external fresh-context evaluator; never let the agent self-certify success inside a polluted context.
5. **Add repeated-failure and no-progress detection**: Hash or fingerprint failure signatures (error type, location, tool call) and halt immediately when the same failure repeats (e.g., 2–3 consecutive occurrences) or progress stalls.
6. **Return structured diagnostics on failure**: Feed raw diagnostic signals (rule ID, file, line, failing assertion) into the next iteration—never vague summaries.
7. **Implement deterministic escalation**: When any budget or failure cap trips, exit cleanly and return structured escalation state (attempts, last error, cost spent, blocker) to a human or parent controller.

## Constraints and Guardrails
- Never deploy an agent loop without all three caps: iteration limit, time limit, and token/cost limit.
- Never allow a loop to weaken tests, disable linters, or modify its own stopping gates to achieve a pass.
- Do not pack large, multi-part artifact generation into one monolithic loop; decompose into smaller verifiable stages.

## Acceptance Criteria
- Every loop has code-enforced `max_iterations`, `max_duration`, `max_tokens`/`max_cost`, and repeated-failure stop rules.
- Success is verified externally against real observations rather than self-reported by the model.
- Exhausted or stalled loops terminate cleanly with structured escalation diagnostics.

## Validation
- Run deterministic unit tests simulating: (a) early success, (b) `max_iterations` exhaustion, (c) `max_cost`/`max_duration` exhaustion, (d) repeated identical failure trigger, and (e) disallowed action rejection.
- Inspect loop logs to verify iteration count, latency, cost, and stop reason are recorded.

## Stopping Conditions
- Stop immediately when the external evaluator confirms the success criteria are met.
- Stop and escalate when any budget (`max_iterations`, `max_duration`, `max_tokens`/`max_cost`) is reached, a repeated failure threshold trips, or a disallowed/high-risk action is required.

## Common Failure Modes
See [references/loop-failure-modes.md](./references/loop-failure-modes.md) for the four primary failure modes (runaway loops, unverified autonomy, uncheckable goals, excessive complexity) and their concrete remedies.

## Supporting References
- [Loop Failure Modes & Reference Controller](./references/loop-failure-modes.md)
