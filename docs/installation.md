# Installation, Synchronization, and Rollback

## Prerequisites
- macOS (primary verified platform), Linux, or WSL with `bash`, `git`, and `python3` (3.9+).
- No third-party Python or Node packages required.

## Quick Start

```bash
# 1. Validate repository integrity and secret hygiene
./scripts/validate.sh

# 2. Preview what will be installed (dry run)
./scripts/install.sh --dry-run

# 3. Install for all detected local agents (skips uninstalled agents safely)
./scripts/install.sh

# 4. Install or sync a specific agent target (positional alias or --agent)
./scripts/sync.sh agy             # alias for antigravity
./scripts/sync.sh claude          # alias for claude-code
./scripts/sync.sh codex           # OpenAI Codex (add --allow-uninstalled if staging early)
./scripts/sync.sh all             # all detected agents
./scripts/install.sh --agent antigravity
./scripts/install.sh --agent claude-code

# 5. Inspect deployment status, revision pins, and symlink health
./scripts/status.sh
```

## Synchronizing After Updates

After pulling or merging reviewed commits on `main`:

```bash
./scripts/validate.sh
./scripts/sync.sh --dry-run
./scripts/sync.sh
```

### Clean-Tree Protection
By default, `install.sh` and `sync.sh` refuse to deploy if the Git working tree has uncommitted changes, preventing unreviewed edits from propagating silently. Commit changes first, use `--dry-run` to preview, or explicitly override with `--allow-dirty` only during local testing.

### Uninstalled Agents
Agents that are not detected on the machine (for example, Codex CLI when not installed) are skipped automatically without creating config directories or modifying authentication. To stage an uninstalled agent's files intentionally (for testing or pre-provisioning), pass `--agent codex --allow-uninstalled`.

## Backups and Rollback

Every mutating `install.sh` or `sync.sh` invocation snapshots all affected files and prior state into `~/.agent-skills/backups/<timestamp>-<command>/` before making changes.

```bash
# List available backups
./scripts/rollback.sh --list

# Preview rollback of the latest change
./scripts/rollback.sh --dry-run

# Roll back the latest change (restores original user files & removes newly added links)
./scripts/rollback.sh

# Roll back to a specific backup ID
./scripts/rollback.sh --backup <backup-id>
```

## Windows & WSL Compatibility
- **WSL (Ubuntu/Debian/etc.)**: Fully supported using POSIX symlinks inside the WSL filesystem (`$HOME`). Avoid symlinking across `/mnt/c` boundaries for performance and permission consistency.
- **Native Windows (PowerShell / Git Bash)**:
  - Native Windows symlinks require Windows Developer Mode or elevated privileges.
  - Use copy mode when symlinks are unavailable: `python3 scripts/lib/manager.py install --mode copy`.
  - In copy mode, `manager.py` records SHA-256 digests in `~/.agent-skills/state.json` and detects local user drift before overwriting.
  - Platform paths map `~` to `%USERPROFILE%` (e.g., `%USERPROFILE%\.claude\`, `%USERPROFILE%\.gemini\`, `%USERPROFILE%\.codex\`).
