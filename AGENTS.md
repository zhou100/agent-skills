# Repository Instructions (`agent-skills`)

This repository is the canonical source of truth for shared engineering principles, modular agent skills, reusable workflows, evaluation rubrics, and cross-platform agent adapters.

## Core Operating Rules
Follow [core/engineering-principles.md](./core/engineering-principles.md) on all tasks.

## Repository Map
- `core/engineering-principles.md` — Concise, model-agnostic always-loaded engineering constitution.
- `skills/<name>/SKILL.md` — Independently reusable skills following the Agent Skills standard (progressive disclosure; supporting material in `references/`, `scripts/`, or `examples/`).
- `workflows/` — Reusable end-to-end engineering procedure guides.
- `evals/` — Evaluation rubrics (`evals/rubrics/`) and activation/regression test cases (`evals/cases/`).
- `adapters/` — Platform-specific configuration templates and metadata for Antigravity, Claude Code, and OpenAI Codex.
- `scripts/` — Deterministic installation, synchronization, validation, status, and rollback commands.
- `references/` — Preserved external source playbooks with attribution (read-only historical inputs).
- `tests/` — Automated unit and integration tests for repository integrity, installation idempotency, and rollback safety.
- `docs/` — Architecture, installation, compatibility, and knowledge-accumulation documentation.

## Contribution Guardrails
- Keep always-loaded instructions concise; move specialized procedures into `skills/` and deep details into `references/`.
- Do not hardcode model identifiers in `core/`, `skills/`, `workflows/`, `evals/`, or `adapters/`.
- Do not duplicate global engineering principles inside every skill.
- Never commit secrets, OAuth tokens, authentication files, session logs, or personal sensitive data.
- Run `./scripts/validate.sh` and `python3 -m unittest discover -s tests -v` before committing or pushing changes.
