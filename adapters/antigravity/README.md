# Google Antigravity Adapter

Synchronizes canonical principles and skills from `agent-skills` to Google Antigravity (CLI, App, and IDE).

## Official Paths Used
- **Global always-on rules**: `~/.gemini/GEMINI.md` (managed section only; preserves unrelated user rules; loaded by CLI, App, and IDE).
- **Global skills**: `~/.gemini/config/skills/<skill-name>` (individual symlinks to `<repo>/skills/<skill-name>`; shared across CLI, App, and IDE).
- **Workspace paths (for reference)**: `<repo>/AGENTS.md`, `<repo>/GEMINI.md`, `<repo>/.agents/rules/*.md`, `<repo>/.agents/skills/<name>/SKILL.md`, `<repo>/.agents/skills.json`.

## Precedence & Budgets
- **Rules**: Cumulative across global (`~/.gemini/GEMINI.md`, `~/.gemini/AGENTS.md`, `~/.gemini/config/rules/*.md`) and workspace (walking up from CWD to git root). Capped at 24,000 bytes per file and 20,000 tokens aggregate.
- **Skills**: Personal in-repo folder > workspace `.agents/skills/` > personal `~/.gemini/config/skills/` > built-in skills. (CLI-only `~/.gemini/antigravity-cli/skills/` and `~/.gemini/skills/` take highest CLI priority; we intentionally target `~/.gemini/config/skills/` so workspace overrides still work and all Antigravity surfaces share the same skills.)
- **Customization budget**: 20,000 tokens shared across active skill descriptions, custom subagents, workflows, and MCP tools.

## Reload Behavior
- Rules are reread automatically before each turn.
- In `agy` CLI, run `/skills reload` or start a new session to refresh skill slash commands.
