# Multi-Agent Platform Compatibility Matrix

Verified against current official documentation and local machine inspection (`2026-12-07`, macOS arm64).

## Summary Matrix

| Capability | Google Antigravity (`agy`) | Claude Code (`claude`) | OpenAI Codex (`codex`) |
| --- | --- | --- | --- |
| **Local status (this host)** | Installed (`1.5.25`) — adapter installed & live-verified (`agy -p`) | Installed (`2.1.337`) — adapter installed & structurally validated (CLI not logged in; live session test pending user `/login`) | Not installed — adapter prepared & temp-home tested, untested live |
| **Global instruction path** | `~/.gemini/GEMINI.md` (shared across CLI, App, IDE; also supports `AGENTS.md` & `~/.gemini/config/rules/*.md`) | `~/.claude/CLAUDE.md` | `~/.codex/AGENTS.md` (or `$CODEX_HOME/AGENTS.md`; `AGENTS.override.md` overrides in same dir) |
| **Project instruction path** | `<repo>/AGENTS.md`, `<repo>/GEMINI.md`, `<repo>/.agents/rules/*.md` (walks CWD -> git root) | `<repo>/CLAUDE.md`, `<repo>/CLAUDE.local.md` | `<repo>/AGENTS.override.md`, `<repo>/AGENTS.md` (walks git root -> CWD) |
| **Global skill path** | `~/.gemini/config/skills/<name>/SKILL.md` (shared across CLI, App, IDE) | `~/.claude/skills/<name>/SKILL.md` | `~/.agents/skills/<name>/SKILL.md` |
| **Project skill path** | `<repo>/.agents/skills/<name>/SKILL.md` (and `.agents/skills.json`) | `<repo>/.claude/skills/<name>/SKILL.md` | `<repo>/.agents/skills/<name>/SKILL.md` |
| **Skill format** | Agent Skills open standard (`SKILL.md` w/ YAML `name`, `description`) | Agent Skills open standard (`SKILL.md` w/ YAML `name`, `description`, optional invocation flags) | Agent Skills open standard (`SKILL.md` w/ YAML `name`, `description`) |
| **Instruction precedence** | Cumulative across global + ancestor dirs up to repo root | Cumulative/concatenated: enterprise -> global -> project -> local | Concatenated global -> repo root -> CWD (closer overrides broader; max 1 file per dir) |
| **Skill precedence** | Personal in-repo dir > workspace `.agents/skills` > `~/.gemini/config/skills` > built-ins *(CLI-only `~/.gemini/antigravity-cli/skills` & `~/.gemini/skills` override all)* | Enterprise > Personal (`~/.claude/skills`) > Project (`.claude/skills`) > Plugins | `$CWD/.agents/skills` > parent dirs > `$REPO_ROOT/.agents/skills` > `$HOME/.agents/skills` > `/etc/codex/skills` > system |
| **Size / token budgets** | Rules: 24 KB/file, 20k tokens aggregate. Skills: 24 KB preloaded cap, 800 lines / 45 KiB read ceiling, 20k tokens shared customization budget | `CLAUDE.md` recommended <200 lines; skill metadata progressive disclosure | Combined `AGENTS.md` cap 32 KiB (`project_doc_max_bytes`); skill metadata ~2% context / ~8,000 chars |
| **Symlink support** | Verified on macOS for individual skill folders in `~/.gemini/config/skills/<name>` | Supported for individual skill folders in `~/.claude/skills/<name>` (preferred over cloud-syncing `~/.claude`) | Supported for individual skill folders in `~/.agents/skills/<name>` (keep symlinks narrow to avoid recursive `notify` watch bloat) |
| **Reload behavior** | Rules reread before each turn; CLI run `/skills reload` or new session for slash commands | Loaded on session initialization; restart Claude Code after syncing | Dynamic filesystem watcher; restart Codex if changes do not appear immediately |

## Platform-Specific Notes & Restrictions
- **Antigravity**: Modular rules in `rules/*.md` require YAML frontmatter with a valid `trigger` (`always_on`, `model_decision`, `glob`, `manual`), whereas standalone `GEMINI.md` / `AGENTS.md` must NOT use trigger frontmatter. We intentionally target `~/.gemini/GEMINI.md` and `~/.gemini/config/skills/` so Antigravity CLI, App, and IDE share one consistent global layer while still allowing workspace `.agents/skills/` to override global skills.
- **Claude Code**: Personal skills (`~/.claude/skills/`) override project skills (`.claude/skills/`) on exact name collisions—keep personal skill names distinct from project-local skills unless an override is intended. On this workstation, `claude 2.1.337` is installed at `~/.local/bin/claude` and all managed files/symlinks pass `./scripts/validate.sh --check-installed`, but live `claude -p` execution returned `Not logged in · Please run /login` (authentication was intentionally left untouched).
- **OpenAI Codex**: Because Codex is not installed on this workstation, its adapter (`adapters/codex/`) is validated statically (manifest schema, template rendering, 32 KiB cap, temp-home install/sync/rollback tests) but has not been live-tested against a running `codex` binary.
