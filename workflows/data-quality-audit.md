# Workflow: Data Quality Audit

Deterministic-first procedure for auditing datasets, schemas, pipelines, and provenance integrity.

## When to Use
- Validating ingested datasets, analytics tables, evaluation fixtures, or memory stores for completeness, accuracy, and schema compliance.

## Relevant Skills (Load Only When Applicable)
- `memory-design` (if auditing agent memory stores, provenance, TTL, or deduplication)
- `agent-evaluation` (if auditing evaluation datasets or labeled benchmark fixtures)

## Procedure
1. **Verify provenance and contract**: Record dataset origin, timestamp, owner, expected schema, primary keys, and freshness SLA.
2. **Run deterministic structural checks**: Write or execute code checks (not manual sampling alone) for:
   - Schema conformance, types, and non-null required columns.
   - Uniqueness and duplicate key detection.
   - Referential integrity and domain/range bounds (dates, amounts, enums).
   - Missingness rates and unexpected distribution shifts.
3. **Inspect edge cases and anomalies**: Pull concrete sample records for every violated rule, redacting sensitive PII/secrets before reporting.
4. **Check privacy and retention compliance**: Verify sensitive fields are properly tagged, minimized, and subject to TTL/deletion rules.
5. **Emit structured audit summary**: Report exact row counts, violation counts per rule, root causes (upstream ingestion vs. transformation), and pass/fail gate status.

## Constraints
- Never estimate counts or fabricate summary statistics—compute every number deterministically with code.
- Never silently drop malformed records without logging counts and provenance.

## Exit Criteria
- Every quality rule has deterministic counts and reproducible query/script evidence.
- Blocking data defects are separated from non-blocking warnings.
