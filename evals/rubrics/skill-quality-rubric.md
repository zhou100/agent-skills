# Rubric: Skill Quality Evaluation

Use this rubric to score new or modified skills in `skills/<name>/SKILL.md` before merging.

## Scoring Scale
- **2 (Meets standard)**: Clear, concise, verifiable, zero gaps.
- **1 (Needs revision)**: Partially addressed, vague, or bloated.
- **0 (Blocking defect)**: Missing required element, contradicts global rules, or causes mis-activation.

## Criteria

| # | Dimension | Pass Standard (Score = 2) | Blocking? |
| --- | --- | --- | --- |
| 1 | **Valid metadata** | Lowercase hyphenated `name` (<=64 chars, matches folder); concise third-person `description` (<=1024 chars) with explicit positive and negative triggers. | Yes |
| 2 | **Genuine reusability** | Represents a meaningful, repeatable engineering capability rather than a one-off article summary or trivial tip. | Yes |
| 3 | **Activation boundaries** | Explicit "Activation Criteria" and "When Not to Use" prevent false-positive activation on unrelated tasks. | Yes |
| 4 | **Actionable procedure** | Concrete step-by-step workflow with required inputs, constraints, acceptance criteria, validation, stopping conditions, and failure modes. | Yes |
| 5 | **Progressive disclosure** | `SKILL.md` stays concise (<500 lines, <24 KB); heavy tables, schemas, and checklists live in `references/` with valid relative links. | Yes |
| 6 | **No duplication & model-agnostic** | Does not copy global principles verbatim; does not hardcode specific model identifiers. | Yes |
| 7 | **Deterministic preference** | Uses scripts, schemas, or objective checks wherever correctness can be guaranteed programmatically. | No (advisory if N/A) |
| 8 | **Activation test coverage** | Covered by at least one positive and one negative case in `evals/cases/skill-activation-cases.json`. | Yes |

## Verdict Rule
- **Pass**: Zero blocking criteria scored `0`, and average score >= 1.75.
- **Fail**: Any blocking criterion scored `0` or average score < 1.75.
