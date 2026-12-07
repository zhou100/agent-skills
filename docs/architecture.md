# Architecture

`agent-skills` is a lightweight, version-controlled knowledge and configuration repository—not an agent runtime or orchestration service.

## Design Goals
1. **Single source of truth**: Maintain engineering principles, modular skills, workflows, and evals once in Git, and project them deterministically onto every installed AI agent platform.
2. **Progressive disclosure**: Keep always-loaded global instructions concise (`core/engineering-principles.md`) so they consume minimal context budget across all platforms. Load specialized skills (`skills/<name>/SKILL.md`) only when a task matches their trigger criteria, and keep bulky checklists/schemas in `references/`.
3. **Non-destructive ownership**: Never overwrite unrelated user instructions or unmanaged local skills. Managed instruction blocks are strictly bounded by `<!-- BEGIN agent-skills:managed -->` and `<!-- END agent-skills:managed -->`.
4. **Deterministic governance**: Prefer pure Python stdlib scripts (`scripts/lib/manager.py`) and automated tests (`tests/test_repository.py`) over manual copying or prose-only checks.
5. **Model-agnostic knowledge**: Canonical files avoid hardcoding model identifiers or treating every source recommendation as universal.

## Information Flow

```text
references/agent-engineering-playbook.md  (preserved external source w/ provenance)
                 │
                 ▼  (curated extraction, PR-reviewed)
    ┌────────────┼────────────┬─────────────┐
    ▼            ▼            ▼             ▼
  core/       skills/     workflows/      evals/
    │            │
    ▼            ▼
adapters/{antigravity,claude-code,codex}/
    │  (templates + declarative adapter.json)
    ▼
scripts/{install,sync,validate,status,rollback}.sh
    │  (clean-tree check, conflict detection, backup, Git rev pin)
    ├──► Antigravity: ~/.gemini/GEMINI.md + ~/.gemini/config/skills/<name>
    ├──► Claude Code: ~/.claude/CLAUDE.md + ~/.claude/skills/<name>
    └──► Codex CLI:   ~/.codex/AGENTS.md  + ~/.agents/skills/<name>
```

## Explicit Non-Goals
This repository intentionally does **not** build an agent scheduler, multi-agent dispatcher, web dashboard, vector database, memory service, or LLM API proxy, and never modifies authentication, credentials, or OS security settings.
