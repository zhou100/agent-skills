---
name: agent-evaluation
description: >-
  Designs and builds outcome and trajectory evaluation suites for AI agents,
  covering tool selection, argument accuracy, call ordering, adversarial edge
  cases, evaluator calibration, multi-run stability, and release gates. Use when
  creating agent evals, benchmarking prompt/tool/model changes, or gating a
  production agent release. Don't use for standard deterministic unit testing of
  non-agent business logic or reviewing a single PR diff (use independent-review
  instead).
---

# Agent Evaluation

Evaluate the entire agent harness across both **outcome** (did the right real-world result happen?) and **trajectory** (did the agent choose valid tools, arguments, ordering, and handoffs within budget?).

## Activation Criteria
- Building an evaluation suite for a new or existing AI agent.
- Gating a production agent release or comparing prompt, tool, workflow, or model revisions.
- Designing tool-call assertions, adversarial cases, or LLM-judge rubrics.
- Measuring multi-run stability, pass rate, latency, and cost regressions.

## When Not to Use
- Writing ordinary unit tests for purely deterministic functions without an agent harness.
- Performing a one-off code or PR review (use `independent-review`).
- Hardening CI gates, observability, or rollback procedures (use `production-hardening`, often paired with this skill for releases).

## Required Inputs
- Target agent scope, tools, state transitions, and acceptance criteria.
- Risk classification of actions (read-only vs. side-effecting) and sandbox/mock environment.
- Release thresholds for critical pass rate, overall pass rate, latency, and cost.

## Procedure
1. **Separate outcome checks from trajectory checks**:
   - **Outcome**: Verify actual external state changes, artifacts, and agreement between real tool results and the final response.
   - **Trajectory**: Verify tool selection, exact arguments, required call ordering, absence of unnecessary or duplicate side-effect calls, and handoff fidelity.
2. **Choose deterministic checks first**: Use code assertions for schemas, exact facts, permissions, call ordering, and budgets. Introduce a model-based judge only where criteria genuinely require semantic interpretation.
3. **Build comprehensive case coverage**: Populate all 10 required categories from [references/eval-coverage-matrix.md](./references/eval-coverage-matrix.md) (happy paths, boundaries, missing/conflicting data, tool outages, duplicate side effects, multi-turn updates, prompt injections, handoffs, budget overruns, user cancellations).
4. **Isolate external side effects**: Run mutating and financial test cases against mocks or deterministic sandboxes—never against live production systems.
5. **Calibrate and test the evaluator itself**: Run every custom checker or rubric judge on labeled known-good, known-bad, multi-solution, incomplete, and paraphrased examples before trusting its scores.
6. **Measure stability across repeated runs**: Repeat critical cases multiple times (`N >= 3` or target statistical confidence) and enforce explicit release gates (e.g., critical pass rate 100%, side-effect errors 0, latency/cost within budget).

## Constraints and Guardrails
- Never treat one successful manual demo as evidence of reliability.
- Never let the agent under test edit evaluation cases, rubrics, or pass/fail thresholds.
- Never assume an eloquent final response proves a tool succeeded—inspect actual state and traces.

## Acceptance Criteria
- Eval suite tests both outcome and trajectory across normal, boundary, failure, and adversarial categories.
- Deterministic checks cover all exact rules; any rubric judge is validated on labeled examples.
- Repeated runs report pass rate, side-effect error count, p95 latency, and mean cost against explicit release gates.

## Validation
- Verify the evaluator fails known-bad fixtures and passes known-good fixtures (including multiple valid solutions).
- Confirm that introducing an intentional regression (e.g., wrong tool argument or duplicate write) causes the suite to fail.

## Stopping Conditions
- Stop when the eval suite runs reproducibly, evaluator calibration passes, and baseline metrics are recorded.
- Stop and escalate if required mocks/sandboxes for side-effecting tools do not exist yet.

## Common Failure Modes
- **Demo-driven release**: Shipping after 1–2 cherry-picked successes with zero regression coverage.
- **Outcome-only blindness**: Missing dangerous unnecessary tool calls or duplicate writes because the final text looked right.
- **Uncalibrated LLM judge**: A lenient judge silently filling in missing steps or scoring inconsistently across paraphrases.
- **Silent eval gaming**: Allowing the system under test to weaken rubrics or skip failing cases.

## Supporting References
- [Evaluation Coverage Matrix & Release Gates](./references/eval-coverage-matrix.md)
