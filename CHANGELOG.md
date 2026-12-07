# Changelog

All notable changes to this repository are documented in this file.

## [0.1.0] - 2026-12-07

### Added
- Preserved initial reference playbook (`references/agent-engineering-playbook.md`) with source attribution.
- Authored model-agnostic universal engineering principles (`core/engineering-principles.md`) and repository map (`AGENTS.md`).
- Created 9 modular skills under `skills/` following the Agent Skills standard with progressive disclosure and negative activation triggers:
  - `agent-architecture`
  - `tool-engineering`
  - `graph-engineering`
  - `loop-engineering`
  - `multi-agent-handoff`
  - `agent-evaluation`
  - `independent-review`
  - `memory-design`
  - `production-hardening`
- Added 5 reusable workflows under `workflows/`: `feature-development`, `bug-investigation`, `repository-audit`, `data-quality-audit`, and `pull-request-review`.
- Added evaluation rubrics (`evals/rubrics/`) and skill activation test cases (`evals/cases/skill-activation-cases.json`).
- Implemented platform adapters for Google Antigravity, Claude Code, and OpenAI Codex (`adapters/`).
- Implemented deterministic lifecycle scripts (`install.sh`, `sync.sh`, `validate.sh`, `status.sh`, `rollback.sh`) with backup, managed-section preservation, dry-run, Git revision pinning, and rollback.
- Added automated validation and test suite (`tests/test_repository.py`) and full documentation (`docs/`).
