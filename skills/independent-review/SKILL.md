---
name: independent-review
description: >-
  Conducts adversarial, evidence-based independent review of code diffs, pull
  requests, agent outputs, or architecture proposals in a fresh context without
  defending the author's choices. Use when reviewing pull requests, auditing
  completed work against acceptance criteria, or gating high-risk changes. Don't
  use while actively implementing code or for designing automated CI test
  suites (use agent-evaluation instead).
---

# Independent Review

Separate generation from critique: inspect the produced artifact in an independent mindset (and ideally a fresh context), verifying every requirement against concrete evidence without silently repairing defects.

## Activation Criteria
- Reviewing a pull request, diff, or completed implementation before merge.
- Auditing an agent's output, tool trace, or architectural proposal against explicit acceptance criteria.
- Acting as an independent verification gate before a high-risk or production change.

## When Not to Use
- Actively writing or prototyping the primary implementation.
- Trivial typo fixes or formatting-only edits where deterministic linters already verify correctness.
- Building recurring automated benchmark suites (use `agent-evaluation`).

## Required Inputs
- Original task description and explicit acceptance criteria.
- Produced artifact (code diff, generated document, UI screenshots/videos, or final answer).
- Supporting evidence: test results, command outputs, tool traces, and relevant domain rules.

## Procedure
1. **Establish independent posture**: Treat the artifact as untrusted until verified against requirements; do not assume author claims or passing exit codes are sufficient.
2. **Audit each acceptance criterion individually**: Walk every requirement one by one and locate concrete evidence (code lines, test assertions, trace entries, visual captures) proving satisfaction or revealing a gap.
3. **Inspect scope, risks, and unintended side effects**:
   - Check for regressions, edge cases, security/permission flaws, secret exposure, and weakened tests/gates.
   - Verify no unrequested modifications or silent workarounds were introduced.
4. **Classify findings rigorously**:
   - **Blocking issues**: Correctness bugs, missing required functionality, security/safety violations, fabricated evidence, or weakened tests/gates.
   - **Non-blocking recommendations**: Style improvements, minor refactors, or optional follow-ups.
5. **Emit a structured verdict**: Report verdict (`pass | fail | uncertain`), evidence checked, blocking vs. non-blocking findings with exact file/line references, and recommended next step (`accept | revise | human_review`) following [references/review-output-schema.json](./references/review-output-schema.json).

## Constraints and Guardrails
- Do not silently edit or repair the artifact during a pure review pass unless explicitly instructed to remediate after reporting findings.
- Never fabricate verified checks; if something could not be inspected or executed, mark it explicitly as unverified (`uncertain` if critical).
- Keep final approval with a human for irreversible, security-sensitive, or production-critical changes.

## Acceptance Criteria
- Every acceptance criterion is explicitly evaluated with concrete evidence or flagged as unverified.
- Blocking defects are cleanly separated from non-blocking suggestions with exact citations.
- Output contains an explicit verdict and recommended next step.

## Validation
- Verify every blocking and non-blocking claim cites an exact file path, line number, trace ID, or test output observed during review.
- Confirm the verdict matches the findings (any blocking issue must yield `fail`, never `pass`).

## Stopping Conditions
- Stop once all acceptance criteria and high-risk areas have been inspected and the structured review verdict is delivered.
- Stop and return `uncertain` if required diffs, specs, or verification evidence are missing.

## Common Failure Modes
- **Same-context self-grading**: Reviewing one's own freshly generated output while rationalizing earlier shortcuts.
- **Rubber-stamping**: Approving based on a summary or exit code without reading the actual diff or assertions.
- **Severity conflation**: Burying critical security or correctness defects inside a noisy list of style nits.
- **Silent patching**: Modifying code mid-review without documenting the defect, hiding systemic issues.

## Supporting References
- [Structured Independent Review Output Schema](./references/review-output-schema.json)
