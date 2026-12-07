# Loop Failure Modes & Reference Controller

## Four Primary Loop Failure Modes

| Failure Mode | Symptom | Root Cause | Concrete Fix |
| --- | --- | --- | --- |
| **Runaway loop** | Unbounded token/API spend or infinite retries | Missing or prompt-only stop rules | Enforce `max_iterations`, `max_duration`, and `max_cost` in application code |
| **Unverified autonomy** | Agent declares "fixed" while bug remains | Agent grades its own work in a polluted context | Use deterministic checks or a fresh-context independent evaluator |
| **Uncheckable goal** | Oscillating edits that never converge | Vague target ("improve quality") | Replace with measurable pass/fail assertions or scored rubric criteria |
| **Excessive complexity** | Thrashing across unrelated files/parts | One loop attempting a large multi-part artifact | Decompose into a graph or stages with small bounded loops per node |

## Reference Loop Controller Pattern

```python
def run_bounded_loop(task, budget, agent, validator, executor, evaluator):
    state = init_loop_state(task)

    for attempt in range(budget.max_iterations):
        if state.elapsed_seconds >= budget.max_duration:
            return escalate(state, reason="max_duration_exceeded")
        if state.cost >= budget.max_cost or state.tokens >= budget.max_tokens:
            return escalate(state, reason="budget_exceeded")

        proposal = agent.propose_next_action(state)
        action = validator.validate_allowlist(proposal.action)
        observation = executor.execute(action)
        score = evaluator.evaluate(task, observation)
        state.record(attempt, proposal, observation, score)

        if score.passed:
            return succeed(state)
        if state.consecutive_same_failure >= budget.max_repeated_failures:
            return escalate(state, reason="repeated_failure_stop")

    return escalate(state, reason="max_iterations_exceeded")
```
