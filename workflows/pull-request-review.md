# Workflow: Pull Request Review

Structured procedure for reviewing pull requests with high signal and verifiable evidence.

## When to Use
- Reviewing a pull request or branch diff prior to merge.

## Relevant Skills (Load Only When Applicable)
- `independent-review` (activate for non-trivial PRs, production changes, or agent-generated diffs)
- `tool-engineering` / `graph-engineering` / `production-hardening` (activate only if the PR modifies those specific subsystems)

## Procedure
1. **Read intent and scope first**: Review PR description, linked issue, and stated acceptance criteria.
2. **Inspect deterministic CI checks**: Confirm formatting, lint, type checks, tests, and secret scans ran and passed—verify no tests were skipped or weakened.
3. **Review the full diff critically**:
   - **Correctness**: Logic bugs, boundary conditions, concurrency/idempotency, error handling.
   - **Security & Safety**: Authz checks, input validation, secret handling, irreversible action guards.
   - **Scope & Maintainability**: Unnecessary complexity, duplicated systems, missing docs/tests.
4. **Verify claims against code and tests**: Confirm new tests actually assert the claimed behavior and would fail if the fix were reverted.
5. **Deliver structured feedback**: Separate blocking defects from non-blocking suggestions with exact file/line citations and clear accept/revise/human-review recommendation.

## Exit Criteria
- Clear verdict (`pass`, `fail`, or `uncertain`) backed by cited files, lines, and test evidence.
- No blocking defects left unaddressed or disguised as optional nits.
