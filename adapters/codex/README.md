# OpenAI Codex Adapter

Synchronizes canonical principles and skills from `agent-skills` to OpenAI Codex CLI.

## Official Paths Used
- **Global instructions**: `~/.codex/AGENTS.md` (or `$CODEX_HOME/AGENTS.md` if `CODEX_HOME` is set; managed section only, preserving existing user rules). Note that `AGENTS.override.md` in the same directory takes priority over `AGENTS.md` if present.
- **Global skills**: `~/.agents/skills/<skill-name>` (individual symlinks to `<repo>/skills/<skill-name>`, following the Agent Skills standard). Symlinks are restricted cleanly to individual skill folders so Codex's recursive file watcher (`notify`) does not watch unrelated directory trees.
- **Project paths (for reference)**: `<repo>/AGENTS.override.md`, `<repo>/AGENTS.md`, `<repo>/.agents/skills/<name>/SKILL.md`.

## Precedence & Budgets
- **Instructions**: Concatenated from global (`~/.codex/AGENTS.md`) down through repository root to `$CWD`, capped at 32 KiB (`project_doc_max_bytes`). Closer files override broader files.
- **Skills**: `$CWD/.agents/skills` > intermediate parent dirs > `$REPO_ROOT/.agents/skills` > `$HOME/.agents/skills` > `/etc/codex/skills` > system built-ins.
- **Reload**: Codex watches skill directories via filesystem events; restart Codex if new or edited skills do not appear immediately.

## Uninstalled Agent Safety
- When Codex is not installed on the workstation, `./scripts/install.sh` skips Codex automatically without creating `~/.codex` or modifying authentication. Once Codex is installed, run `./scripts/install.sh --agent codex`.
