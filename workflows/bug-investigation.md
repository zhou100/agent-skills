# Workflow: Bug Investigation

Evidence-first procedure for diagnosing, fixing, and preventing regressions.

## When to Use
- Investigating failing tests, runtime errors, unexpected behavior, or production incidents.

## Relevant Skills (Load Only When Applicable)
- `loop-engineering` (only if the bug involves an unbounded, stalled, or self-grading agent loop)
- `tool-engineering` (only if the bug involves malformed tool calls or duplicate side effects)
- `independent-review` (for high-risk fixes before release)

## Procedure
1. **Reproduce deterministically**: Capture the exact failing command, input payload, environment state, and observed vs. expected outcome.
2. **Isolate root cause with evidence**: Inspect logs, stack traces, git history, and relevant code paths; separate confirmed facts from hypotheses.
3. **Write a failing regression test first**: Verify the test fails against the unpatched implementation for the exact root cause.
4. **Implement the minimal safe fix**: Patch the root cause without masking symptoms, disabling checks, or weakening existing tests.
5. **Verify fix and surrounding suite**: Confirm the new regression test passes and the broader test suite remains green.
6. **Record incident-to-regression trace**: Document root cause, blast radius, fix, and any remaining caveats or follow-up hardening tasks.

## Stopping Conditions
- Stop if reproduction cannot be established after bounded investigation; report exact evidence gathered and missing inputs needed.
- Never apply speculative patches when root cause is unconfirmed.

## Exit Criteria
- Root cause is proven by evidence.
- Failing-before / passing-after regression test exists.
- No existing test assertions were weakened.
