# Workflow: Repository Audit

Structured health, security, maintainability, and configuration audit for a code or knowledge repository.

## When to Use
- Onboarding onto an unfamiliar repository, preparing a release, or performing periodic governance checks.

## Relevant Skills (Load Only When Applicable)
- `production-hardening` (if auditing an agent system for production readiness)
- `independent-review` (for objective severity classification and evidence reporting)

## Procedure
1. **Map structure and entrypoints**: Identify languages, build/test commands, CI gates, configuration files, and ownership boundaries.
2. **Audit security and secrets**: Scan tracked files and configs for hardcoded secrets, tokens, overly permissive access controls, or unsafe defaults.
3. **Verify deterministic gates**: Run existing linters, type checks, validators, and test suites; note missing gates, skipped tests, or flaky behavior.
4. **Check documentation and link integrity**: Verify README instructions match actual commands and check for broken internal links or stale scripts.
5. **Assess architecture and debt**: Identify duplicated systems, unbounded loops/retries, missing error handling, or high-blast-radius scripts lacking dry-run/rollback.
6. **Produce a prioritized audit report**: Classify findings into Blocking (P0/P1), Important (P2), and Advisory (P3) with exact file/line citations and verifiable remediation steps.

## Exit Criteria
- Every finding cites concrete files, lines, or command outputs.
- Unchecked areas and environment limitations are explicitly documented.
