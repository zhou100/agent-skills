# Contributing & Future Knowledge Accumulation

This repository grows deliberately over time. Do **not** convert every article or note into a skill—a skill must represent a meaningful, repeatable engineering capability with clear activation boundaries.

## Knowledge Accumulation Workflow

1. **Receive new input**: An article, paper, video transcript, engineering lesson, or postmortem/incident report.
2. **Preserve source and provenance**: Add raw reference material under `references/` with explicit origin URL, retrieval date, and attribution header (never commit proprietary documents without authorization).
3. **Extract actionable engineering knowledge**: Distill model-agnostic principles, concrete procedures, failure modes, and deterministic checks.
4. **Classify destination carefully**:
   - **Always-on invariant across all tasks?** -> `core/engineering-principles.md` (keep strictly concise).
   - **Repeatable multi-step specialized capability?** -> `skills/<name>/SKILL.md` (+ `references/` or `scripts/`).
   - **End-to-end human/agent work routine?** -> `workflows/<name>.md`.
   - **Scoring standard or regression test?** -> `evals/rubrics/` or `evals/cases/`.
   - **Historical context only?** -> Keep in `references/`.
5. **Check for duplication and contradictions**: Search existing rules and skills first; never duplicate `core/engineering-principles.md` inside skills.
6. **Update canonical files**: Follow the Skill Design Standard (`name`, `description` with negative triggers, all required sections, `<500` lines, `<24 KB`, relative links).
7. **Add evaluation / regression cases**: Add at least one positive and one negative trigger case to `evals/cases/skill-activation-cases.json`, and update `tests/` if behavior changed.
8. **Open a branch and pull request**: Never push unreviewed edits directly to `main` after initial baseline.
9. **Validate and review**:
   ```bash
   ./scripts/validate.sh
   python3 -m unittest discover -s tests -v
   ```
   Review changes against `evals/rubrics/skill-quality-rubric.md`.
10. **Tag-based release & rollback (for `agent_ops` / downstream consumers)**:
    - Downstream orchestration systems (`agent_ops`) pin to immutable release tags (e.g., `v0.1.0`), never floating directly on `main`.
    - After a PR passes `./scripts/validate.sh`, `evals/`, and `python3 -m unittest discover -s tests -v` and merges to `main`, create and push a new annotated tag:
      ```bash
      git tag -a v0.1.0 -m "Release v0.1.0"
      git push origin v0.1.0
      ```
    - **Rollback** at the release layer is switching the pinned tag back to the previous known-good version (e.g., `git checkout v0.1.0 && ./scripts/sync.sh`), complemented by `./scripts/rollback.sh` for local dotfile restoration.
11. **Synchronize approved changes**: After checking out the target release tag (or approved commit), run `./scripts/sync.sh --dry-run` followed by `./scripts/sync.sh <target>` (e.g., `agy`, `claude`, `codex`, or `all`), then reload or restart your agent sessions.

## Secret & Privacy Policy
Never commit API keys, OAuth tokens, authentication files, private session logs, or sensitive personal data. `./scripts/validate.sh` runs an automated secret scan that blocks accidental leaks.
