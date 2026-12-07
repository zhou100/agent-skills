# Universal Agent Skills Repository (`agent-skills`)

Centralized, version-controlled single source of truth for shared engineering principles, modular AI agent skills, reusable workflows, evaluation rubrics, and cross-platform agent adapters across:

- **Google Antigravity** (`agy` CLI / App / IDE)
- **Claude Code** (`claude`)
- **OpenAI Codex** (`codex`)
- Future AI agents supporting the open Agent Skills standard

## Repository Layout

```text
agent-skills/
├── core/engineering-principles.md   # Concise, model-agnostic always-on constitution
├── skills/<name>/SKILL.md           # 9 modular skills (+ progressive-disclosure references/)
├── workflows/                       # 5 reusable engineering workflows
├── evals/                           # Rubrics and positive/negative skill activation cases
├── adapters/                        # Antigravity, Claude Code, and Codex templates & metadata
├── scripts/                         # install.sh, sync.sh, validate.sh, status.sh, rollback.sh
├── references/                      # Preserved source playbooks with attribution
├── tests/                           # Automated validation, idempotency, and rollback tests
└── docs/                            # Architecture, installation, compatibility, contributing
```

## Included Skills

| Skill | Purpose |
| --- | --- |
| `agent-architecture` | Minimal viable topology selection and Learn/Guard/Review/Score layers |
| `tool-engineering` | Narrow tool contracts, strict schemas, read/write separation, idempotency |
| `graph-engineering` | Explicit state graphs, deterministic routing, parallel fan-out/fan-in, durable HITL |
| `loop-engineering` | Bounded iterative loops with budgets, external evaluators, and stop rules |
| `multi-agent-handoff` | Specialist boundaries and typed JSON handoff envelopes |
| `agent-evaluation` | Outcome + trajectory eval suites, evaluator calibration, multi-run release gates |
| `independent-review` | Fresh-context adversarial review of diffs, PRs, and agent artifacts |
| `memory-design` | Four-tier memory separation, provenance, async extraction, TTL, user controls |
| `production-hardening` | Deterministic CI/CD gates, anti-gaming controls, redacted tracing, rollout/rollback |

## Common Commands

```bash
# Validate skills, links, config generation, eval cases, and secret hygiene
./scripts/validate.sh

# Run automated unit and integration tests
python3 -m unittest discover -s tests -v

# Preview installation without modifying any files
./scripts/install.sh --dry-run

# Install for all detected local agents (or target one explicitly)
./scripts/install.sh
./scripts/install.sh --agent antigravity

# Synchronize approved Git commits / tags to managed agents
./scripts/sync.sh --dry-run
./scripts/sync.sh                 # All detected / previously synced agents
./scripts/sync.sh agy             # Antigravity (~/.gemini/GEMINI.md + ~/.gemini/config/skills/)
./scripts/sync.sh claude          # Claude Code (~/.claude/CLAUDE.md + ~/.claude/skills/)
./scripts/sync.sh codex           # Codex (~/.codex/AGENTS.md + ~/.agents/skills/)
./scripts/sync.sh all             # All detected agents

# Check deployment status, revision pins, and symlink health
./scripts/status.sh

# List backups or roll back the latest change safely
./scripts/rollback.sh --list
./scripts/rollback.sh
```

## Adding New Knowledge

Follow the 10-step knowledge accumulation process in [docs/contributing.md](./docs/contributing.md): preserve provenance under `references/`, extract model-agnostic guidance into the right layer (`core/`, `skills/`, `workflows/`, or `evals/`), add activation/regression tests, run `./scripts/validate.sh`, open a PR, and synchronize approved commits via `./scripts/sync.sh`.

## Documentation
- [Architecture](./docs/architecture.md)
- [Installation, Sync & Rollback](./docs/installation.md)
- [Multi-Agent Compatibility](./docs/compatibility.md)
- [Contributing & Knowledge Accumulation](./docs/contributing.md)
- [Changelog](./CHANGELOG.md)
