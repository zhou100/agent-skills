# Workflow: Feature Development

Reusable end-to-end procedure for implementing new capabilities safely with minimal unnecessary complexity.

## When to Use
- Adding a new feature, endpoint, CLI command, skill, or module to an existing repository.

## Relevant Skills (Load Only When Applicable)
- `agent-architecture` (only if the feature introduces or redesigns an AI agent system)
- `tool-engineering` (only if adding/modifying agent-facing tools)
- `independent-review` (recommended before final merge for non-trivial changes)

## Procedure
1. **Inspect existing code and conventions**: Locate the nearest existing modules, tests, schemas, and documentation. Verify what infrastructure already exists before creating new abstractions.
2. **Define measurable acceptance criteria**: Write explicit, testable pass/fail criteria and non-goals before editing code.
3. **Choose the simplest sufficient design**: Prefer deterministic code for exact logic and minimal diffs over speculative frameworks.
4. **Write or update tests first where practical**: Ensure new behavior has failing or explicit unit/integration coverage before finalizing the implementation.
5. **Implement incrementally**: Keep changes focused, small, and cohesive; avoid unrelated refactors.
6. **Run deterministic verification**: Execute formatting, linting, type checks, unit/integration tests, and secret checks—inspect actual output, not just exit codes.
7. **Run an independent review for non-trivial changes**: Check diff against every acceptance criterion, looking for regressions, missing edge cases, and unintended side effects.
8. **Document assumptions and limits**: Update README/docs/changelog if public interfaces or behavior changed.

## Exit Criteria
- All acceptance criteria verified with concrete evidence.
- Existing tests remain intact and passing without weakened assertions.
- Diff is clean, scoped, and free of secrets or temporary artifacts.
