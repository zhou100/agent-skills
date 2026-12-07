# Claude Code Adapter

Synchronizes canonical principles and skills from `agent-skills` to Claude Code.

## Official Paths Used
- **Global instructions**: `~/.claude/CLAUDE.md` (managed section only; preserves existing user instructions; kept concise under Claude Code's recommended 200-line ceiling).
- **Global skills**: `~/.claude/skills/<skill-name>` (individual symlinks to `<repo>/skills/<skill-name>`, adhering to the open Agent Skills standard).
- **Project paths (for reference)**: `<repo>/CLAUDE.md`, `<repo>/CLAUDE.local.md`, `<repo>/.claude/skills/<name>/SKILL.md`.

## Precedence & Reload Behavior
- **`CLAUDE.md`**: Cumulative/concatenated from enterprise -> global (`~/.claude/CLAUDE.md`) -> project (`./CLAUDE.md`) -> local overrides (`./CLAUDE.local.md`).
- **Skills**: Enterprise > Personal (`~/.claude/skills/`) > Project (`.claude/skills/`) > Plugins.
- **Reload**: Memory and skill registries load at session initialization; restart Claude Code after running `./scripts/sync.sh`.
- **Cloud-sync warning**: Never place `~/.claude` inside Dropbox/OneDrive; use this Git-backed symlink workflow instead.
