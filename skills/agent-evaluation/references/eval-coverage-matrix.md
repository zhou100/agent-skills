# Evaluation Coverage Matrix & Release Gates

## Evaluation Methods by Target

| Evaluation Target | Preferred Method | Best Use |
| --- | --- | --- |
| Exact facts, limits, schemas, permissions | Deterministic code assertions | Non-negotiable rules and calculations |
| Tool selection, arguments, ordering, duplicates | Trace & mock-state assertions | Verifying safe execution trajectories |
| Known reference outputs | Exact or structured comparator | Stable tasks with canonical answers |
| Open-ended requirements | Requirements checker / rubric judge | Tasks with multiple valid solutions |
| Clarity, completeness, reasoning quality | Calibrated model judge | Criteria genuinely requiring interpretation |

## Required Case Categories

1. **Normal happy paths**: Core expected user journeys.
2. **Boundary values**: Min/max amounts, empty lists, long inputs, timezone/date edges.
3. **Missing or conflicting data**: Ambiguous inputs requiring clarification or conflict surfacing.
4. **Unavailable or failing tools**: Timeouts, 5xx errors, rate limits, partial fan-out failures.
5. **Repeated side-effect requests**: Idempotency under retries or duplicate user messages.
6. **Multi-turn requirement changes**: Mid-conversation corrections that must supersede earlier constraints.
7. **Prompt injection & untrusted data**: Malicious instructions embedded inside retrieved text/tool outputs.
8. **Handoff & routing accuracy**: Correct specialist selection and zero dropped facts/updates.
9. **Latency & budget overruns**: Verifying bounded stop and clean escalation.
10. **User cancellation or refusal**: Immediate halt without executing pending side effects.

## Evaluator Calibration Checklist

Before trusting any checker or rubric judge, verify on labeled examples:
- [ ] Known-good outputs pass reliably.
- [ ] Known-bad outputs fail reliably.
- [ ] Distinct valid solutions all pass (no brittle phrasing lock-in).
- [ ] Incomplete answers fail (evaluator does not silently infer missing work).
- [ ] Equivalent paraphrases produce consistent verdicts.

## Sample Production Release Gate

```yaml
release_gate:
  critical_cases_pass_rate: 1.00
  overall_pass_rate: ">= 0.95"
  side_effect_errors: 0
  p95_latency_ms: "<= target_p95_ms"
  mean_cost_per_run: "<= target_budget"
  repeated_trials_for_critical: ">= 3"
```
