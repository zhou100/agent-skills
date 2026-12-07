#!/usr/bin/env python3
"""Deterministic management engine for the agent-skills repository.

Supports: install, sync, validate, status, rollback.
Uses Python 3.9+ standard library only (zero third-party dependencies).
"""

from __future__ import annotations

import argparse
import hashlib
import json
import os
import platform
import re
import shutil
import subprocess
import sys
from datetime import datetime, timezone
from pathlib import Path
from typing import Any, Dict, List, Optional, Sequence, Tuple

BEGIN_MARKER = "<!-- BEGIN agent-skills:managed -->"
END_MARKER = "<!-- END agent-skills:managed -->"

AGENT_ALIASES: Dict[str, str] = {
    "agy": "antigravity",
    "claude": "claude-code",
}

SKILL_NAME_RE = re.compile(r"^[a-z0-9]+(-[a-z0-9]+)*$")
MD_LINK_RE = re.compile(r"!?\[[^\]]*\]\(([^)]+)\)")

REQUIRED_SKILL_SECTIONS = [
    "Activation Criteria",
    "When Not to Use",
    "Required Inputs",
    "Procedure",
    "Constraints and Guardrails",
    "Acceptance Criteria",
    "Validation",
    "Stopping Conditions",
    "Common Failure Modes",
]

# Constructed via concatenation so this file never trips its own scanner.
SECRET_PATTERNS: List[Tuple[str, re.Pattern[str]]] = [
    ("GitHub PAT (fine-grained)", re.compile("github_" + "pat_[A-Za-z0-9_]{20,}")),
    ("GitHub Classic Token", re.compile("gh" + "[pousr]_[A-Za-z0-9]{20,}")),
    ("OpenAI/Anthropic Secret Key", re.compile("sk-" + "(?:ant-)?[A-Za-z0-9_-]{20,}")),
    ("Google API Key", re.compile("AI" + "za[0-9A-Za-z_-]{35}")),
    ("AWS Access Key ID", re.compile("AK" + "IA[0-9A-Z]{16}")),
    ("Private Key PEM Block", re.compile("-----BEGIN " + "(?:RSA |EC |OPENSSH |DSA )?PRIVATE KEY-----")),
]

FORBIDDEN_FILENAMES = {
    ".env",
    "hosts.yml",
    "credentials.json",
    "oauth_tokens.json",
}
FORBIDDEN_SUFFIXES = (".pem", ".key", ".p12", ".pfx")

# Model identifiers that must not be hardcoded outside historical references/.
HARDCODED_MODEL_PATTERNS = [
    re.compile(r"\bGemini\s+Neon\s+4\b", re.IGNORECASE),
    re.compile(r"\bgemini-(?:1\.5|2\.0|2\.5|3\.0)-[a-z0-9-]+\b", re.IGNORECASE),
    re.compile(r"\bclaude-(?:3|3\.5|3\.7|4)-[a-z0-9-]+\b", re.IGNORECASE),
    re.compile(r"\bgpt-(?:4|4o|4\.1|5)(?:-[a-z0-9-]+)?\b", re.IGNORECASE),
    re.compile(r"\bo[134]-(?:mini|preview|pro)\b", re.IGNORECASE),
]


class ManagerError(RuntimeError):
    """Expected operational error reported cleanly to the user."""


def detect_os() -> str:
    sys_name = platform.system()
    if sys_name == "Darwin":
        return "macos"
    if sys_name == "Linux":
        try:
            ver = Path("/proc/version").read_text(encoding="utf-8", errors="ignore").lower()
            if "microsoft" in ver or "wsl" in ver:
                return "wsl"
        except OSError:
            pass
        return "linux"
    if sys_name == "Windows":
        return "windows"
    return sys_name.lower()


def default_repo_root() -> Path:
    return Path(__file__).resolve().parents[2]


def run_git(repo: Path, args: Sequence[str]) -> Tuple[int, str, str]:
    proc = subprocess.run(
        ["git", "-C", str(repo), *args],
        stdout=subprocess.PIPE,
        stderr=subprocess.PIPE,
        text=True,
        check=False,
    )
    return proc.returncode, proc.stdout.strip(), proc.stderr.strip()


def get_git_revision(repo: Path) -> str:
    code, out, _ = run_git(repo, ["rev-parse", "HEAD"])
    if code == 0 and out:
        return out
    return "uncommitted"


def get_git_short_revision(repo: Path) -> str:
    code, out, _ = run_git(repo, ["rev-parse", "--short=12", "HEAD"])
    if code == 0 and out:
        return out
    return "uncommitted"


def is_git_dirty(repo: Path) -> bool:
    code, out, _ = run_git(repo, ["status", "--porcelain"])
    if code != 0:
        return True
    return bool(out.strip())


def expand_home_path(raw: str, home: Path) -> Path:
    if raw.startswith("~/"):
        return home / raw[2:]
    if raw == "~":
        return home
    return Path(raw)


def resolve_instruction_path(adapter: Dict[str, Any], home: Path) -> Path:
    env_key = adapter.get("global_instruction_env_dir")
    if env_key and os.environ.get(env_key):
        base = expand_home_path(os.environ[env_key], home)
        return base / Path(adapter["global_instruction_path"]).name
    return expand_home_path(adapter["global_instruction_path"], home)


def resolve_skills_dir(adapter: Dict[str, Any], home: Path) -> Path:
    return expand_home_path(adapter["global_skills_dir"], home)


def load_adapters(repo: Path) -> Dict[str, Dict[str, Any]]:
    adapters: Dict[str, Dict[str, Any]] = {}
    adapters_dir = repo / "adapters"
    if not adapters_dir.is_dir():
        return adapters
    for child in sorted(adapters_dir.iterdir()):
        manifest = child / "adapter.json"
        if child.is_dir() and manifest.is_file():
            data = json.loads(manifest.read_text(encoding="utf-8"))
            data["_dir"] = str(child)
            adapters[data["name"]] = data
    return adapters


def detect_agent_installation(adapter: Dict[str, Any], home: Path) -> Tuple[bool, Optional[str]]:
    """Detect whether an agent CLI or config directory is installed on this machine."""
    for candidate in adapter.get("binary_candidates", []):
        if "/" in candidate or candidate.startswith("~"):
            path = expand_home_path(candidate, home)
            if path.is_file() and os.access(path, os.X_OK):
                return True, str(path)
        else:
            found = shutil.which(candidate)
            if found:
                return True, found
    cfg_dir = adapter.get("config_dir")
    if cfg_dir:
        cfg_path = expand_home_path(cfg_dir, home)
        if cfg_path.is_dir():
            return True, f"config:{cfg_path}"
    return False, None


def list_repo_skills(repo: Path) -> List[Path]:
    skills_dir = repo / "skills"
    if not skills_dir.is_dir():
        return []
    return sorted(p for p in skills_dir.iterdir() if p.is_dir() and not p.name.startswith("."))


def parse_frontmatter(text: str) -> Tuple[Optional[Dict[str, str]], str, List[str]]:
    """Parse simple YAML frontmatter (single-line and folded/literal multiline strings)."""
    errors: List[str] = []
    lines = text.splitlines()
    if not lines or lines[0].strip() != "---":
        return None, text, ["Missing opening YAML frontmatter delimiter '---'"]

    end_idx: Optional[int] = None
    for idx in range(1, len(lines)):
        if lines[idx].strip() == "---":
            end_idx = idx
            break
    if end_idx is None:
        return None, text, ["Missing closing YAML frontmatter delimiter '---'"]

    fm_lines = lines[1:end_idx]
    body = "\n".join(lines[end_idx + 1 :]).lstrip("\n")
    data: Dict[str, str] = {}

    i = 0
    while i < len(fm_lines):
        line = fm_lines[i]
        if not line.strip() or line.lstrip().startswith("#"):
            i += 1
            continue
        match = re.match(r"^([A-Za-z0-9_-]+):\s*(.*)$", line)
        if not match:
            errors.append(f"Unrecognized frontmatter line: {line!r}")
            i += 1
            continue
        key, val = match.group(1), match.group(2).strip()
        if val in (">-", ">", "|-", "|"):
            block: List[str] = []
            i += 1
            while i < len(fm_lines) and (fm_lines[i].startswith(" ") or fm_lines[i].startswith("\t") or not fm_lines[i].strip()):
                block.append(fm_lines[i].strip())
                i += 1
            if val.startswith(">"):
                data[key] = " ".join(part for part in block if part).strip()
            else:
                data[key] = "\n".join(block).strip()
            continue
        if (val.startswith('"') and val.endswith('"')) or (val.startswith("'") and val.endswith("'")):
            val = val[1:-1]
        data[key] = val
        i += 1

    return data, body, errors


def render_adapter_instruction(repo: Path, adapter: Dict[str, Any], revision: str) -> str:
    tmpl_path = Path(adapter["_dir"]) / adapter["template"]
    tmpl = tmpl_path.read_text(encoding="utf-8")
    principles = (repo / "core" / "engineering-principles.md").read_text(encoding="utf-8").strip()
    rendered = (
        tmpl.replace("{{CORE_PRINCIPLES}}", principles)
        .replace("{{REPO_REVISION}}", revision)
        .replace("{{REPO_PATH}}", str(repo))
        .strip()
    )
    return f"{BEGIN_MARKER}\n{rendered}\n{END_MARKER}\n"


def merge_managed_section(existing: Optional[str], managed_block: str) -> Tuple[str, Optional[str]]:
    """Merge managed_block into existing file content while preserving unrelated user content.

    Returns (new_content, conflict_message).
    """
    if existing is None:
        return managed_block, None

    begin_count = existing.count(BEGIN_MARKER)
    end_count = existing.count(END_MARKER)
    if begin_count != end_count or begin_count > 1:
        return existing, (
            f"Malformed or duplicate managed section markers "
            f"(begin={begin_count}, end={end_count}). Resolve manually before syncing."
        )

    if begin_count == 1:
        b_idx = existing.index(BEGIN_MARKER)
        e_idx = existing.index(END_MARKER)
        if e_idx < b_idx:
            return existing, "Managed section END marker appears before BEGIN marker."
        before = existing[:b_idx]
        after = existing[e_idx + len(END_MARKER) :]
        if after.startswith("\n"):
            after = after[1:]
        combined = before + managed_block + after
        return combined, None

    # No managed block yet: check for obvious contradictory manual block header or append cleanly.
    stripped = existing.rstrip("\n")
    if not stripped:
        return managed_block, None
    return stripped + "\n\n" + managed_block, None


def sha256_dir(path: Path) -> str:
    h = hashlib.sha256()
    for file_path in sorted(p for p in path.rglob("*") if p.is_file()):
        rel = file_path.relative_to(path).as_posix()
        h.update(rel.encode("utf-8"))
        h.update(b"\0")
        h.update(file_path.read_bytes())
        h.update(b"\0")
    return h.hexdigest()


def state_dir_for(home: Path) -> Path:
    return home / ".agent-skills"


def state_file_for(home: Path) -> Path:
    return state_dir_for(home) / "state.json"


def backups_dir_for(home: Path) -> Path:
    return state_dir_for(home) / "backups"


def load_state(home: Path) -> Dict[str, Any]:
    sf = state_file_for(home)
    if not sf.is_file():
        return {"schema_version": "1.0", "agents": {}}
    return json.loads(sf.read_text(encoding="utf-8"))


def save_state(home: Path, state: Dict[str, Any]) -> None:
    sf = state_file_for(home)
    sf.parent.mkdir(parents=True, exist_ok=True)
    sf.write_text(json.dumps(state, indent=2, sort_keys=True) + "\n", encoding="utf-8")


def parse_agent_selection(
    raw_agents: Optional[List[str]],
    adapters: Dict[str, Dict[str, Any]],
    home: Path,
    state: Dict[str, Any],
    command: str,
    allow_uninstalled: bool,
) -> Tuple[List[str], List[str]]:
    """Return (selected_agents, skipped_messages)."""
    skipped: List[str] = []
    if raw_agents:
        requested: List[str] = []
        for item in raw_agents:
            for part in item.split(","):
                name = part.strip().lower()
                if not name:
                    continue
                name = AGENT_ALIASES.get(name, name)
                if name == "all":
                    requested.extend(sorted(adapters.keys()))
                else:
                    if name not in adapters:
                        alias_hint = ", ".join(f"{k}->{v}" for k, v in sorted(AGENT_ALIASES.items()))
                        raise ManagerError(
                            f"Unknown agent '{name}'. Available: {', '.join(sorted(adapters.keys()))}, all "
                            f"(aliases: {alias_hint})"
                        )
                    requested.append(name)
        # Deduplicate preserving order
        deduped = list(dict.fromkeys(requested))
        selected: List[str] = []
        for name in deduped:
            installed, _ = detect_agent_installation(adapters[name], home)
            if not installed and not allow_uninstalled:
                skipped.append(
                    f"Skipping '{name}': not detected as installed (pass --allow-uninstalled to stage anyway)."
                )
                continue
            selected.append(name)
        return selected, skipped

    if command == "sync" and state.get("agents"):
        return sorted(a for a in state["agents"].keys() if a in adapters), skipped

    selected = []
    for name in sorted(adapters.keys()):
        installed, _ = detect_agent_installation(adapters[name], home)
        if installed:
            selected.append(name)
        else:
            skipped.append(f"Skipping '{name}': not installed on this machine (adapter prepared, untouched).")
    return selected, skipped


def plan_agent_sync(
    repo: Path,
    adapter: Dict[str, Any],
    home: Path,
    state: Dict[str, Any],
    revision: str,
    mode: str,
) -> Tuple[List[Dict[str, Any]], List[str]]:
    """Compute deterministic actions and detect conflicts BEFORE modifying anything."""
    actions: List[Dict[str, Any]] = []
    conflicts: List[str] = []

    agent_name = adapter["name"]
    prev_agent_state = state.get("agents", {}).get(agent_name, {})
    prev_skills: Dict[str, Any] = prev_agent_state.get("skills", {})

    # 1. Global instruction file
    instr_path = resolve_instruction_path(adapter, home)
    managed_block = render_adapter_instruction(repo, adapter, revision)
    existing_text = instr_path.read_text(encoding="utf-8") if instr_path.is_file() else None
    merged_text, conflict = merge_managed_section(existing_text, managed_block)
    if conflict:
        conflicts.append(f"{instr_path}: {conflict}")
    else:
        if existing_text != merged_text:
            actions.append(
                {
                    "kind": "write_instruction",
                    "agent": agent_name,
                    "path": str(instr_path),
                    "content": merged_text,
                    "existed": instr_path.exists() or instr_path.is_symlink(),
                }
            )

    # 2. Skills synchronization
    skills_dir = resolve_skills_dir(adapter, home)
    repo_skills = {p.name: p for p in list_repo_skills(repo)}

    for skill_name, src_dir in repo_skills.items():
        dst = skills_dir / skill_name
        src_resolved = src_dir.resolve()
        if mode == "symlink":
            if dst.is_symlink():
                try:
                    current_target = Path(os.readlink(dst))
                    resolved_target = (dst.parent / current_target).resolve() if not current_target.is_absolute() else current_target.resolve()
                except OSError:
                    resolved_target = None
                if resolved_target == src_resolved:
                    continue  # Already up to date (idempotent)
                if skill_name in prev_skills:
                    actions.append(
                        {
                            "kind": "symlink_skill",
                            "agent": agent_name,
                            "skill": skill_name,
                            "src": str(src_resolved),
                            "dst": str(dst),
                            "existed": True,
                        }
                    )
                else:
                    conflicts.append(
                        f"{dst}: existing symlink points to unrelated target '{os.readlink(dst)}'."
                    )
            elif dst.exists():
                # Existing directory/file not managed as symlink
                if skill_name in prev_skills and prev_skills[skill_name].get("mode") == "copy":
                    expected_hash = prev_skills[skill_name].get("sha256")
                    if dst.is_dir() and sha256_dir(dst) == expected_hash:
                        actions.append(
                            {
                                "kind": "symlink_skill",
                                "agent": agent_name,
                                "skill": skill_name,
                                "src": str(src_resolved),
                                "dst": str(dst),
                                "existed": True,
                            }
                        )
                    else:
                        conflicts.append(
                            f"{dst}: previously copied skill was locally modified; refusing to overwrite."
                        )
                else:
                    conflicts.append(
                        f"{dst}: unmanaged existing path conflicts with repo skill '{skill_name}'."
                    )
            else:
                actions.append(
                    {
                        "kind": "symlink_skill",
                        "agent": agent_name,
                        "skill": skill_name,
                        "src": str(src_resolved),
                        "dst": str(dst),
                        "existed": False,
                    }
                )
        else:
            # Copy mode
            src_hash = sha256_dir(src_resolved)
            if dst.is_symlink():
                if skill_name in prev_skills:
                    actions.append(
                        {
                            "kind": "copy_skill",
                            "agent": agent_name,
                            "skill": skill_name,
                            "src": str(src_resolved),
                            "dst": str(dst),
                            "sha256": src_hash,
                            "existed": True,
                        }
                    )
                else:
                    conflicts.append(f"{dst}: unmanaged symlink conflicts with repo skill '{skill_name}'.")
            elif dst.exists():
                if not dst.is_dir():
                    conflicts.append(f"{dst}: unmanaged file conflicts with repo skill '{skill_name}'.")
                    continue
                cur_hash = sha256_dir(dst)
                if cur_hash == src_hash:
                    continue
                if skill_name in prev_skills and prev_skills[skill_name].get("sha256") == cur_hash:
                    actions.append(
                        {
                            "kind": "copy_skill",
                            "agent": agent_name,
                            "skill": skill_name,
                            "src": str(src_resolved),
                            "dst": str(dst),
                            "sha256": src_hash,
                            "existed": True,
                        }
                    )
                else:
                    conflicts.append(
                        f"{dst}: unmanaged or locally modified skill directory conflicts with '{skill_name}'."
                    )
            else:
                actions.append(
                    {
                        "kind": "copy_skill",
                        "agent": agent_name,
                        "skill": skill_name,
                        "src": str(src_resolved),
                        "dst": str(dst),
                        "sha256": src_hash,
                        "existed": False,
                    }
                )

    # 3. Prune previously owned skills removed from repo
    for old_skill in sorted(prev_skills.keys()):
        if old_skill not in repo_skills:
            old_dst = skills_dir / old_skill
            if old_dst.is_symlink() or old_dst.exists():
                actions.append(
                    {
                        "kind": "remove_skill",
                        "agent": agent_name,
                        "skill": old_skill,
                        "dst": str(old_dst),
                        "existed": True,
                    }
                )

    return actions, conflicts


def backup_entry(backup_root: Path, target: Path, idx: int) -> Dict[str, Any]:
    record: Dict[str, Any] = {"path": str(target)}
    if target.is_symlink():
        record["existed"] = True
        record["type"] = "symlink"
        record["symlink_target"] = os.readlink(target)
    elif target.is_file():
        record["existed"] = True
        record["type"] = "file"
        rel = f"files/{idx}_{target.name}"
        dest = backup_root / rel
        dest.parent.mkdir(parents=True, exist_ok=True)
        shutil.copy2(target, dest)
        record["backup_rel"] = rel
    elif target.is_dir():
        record["existed"] = True
        record["type"] = "dir"
        rel = f"dirs/{idx}_{target.name}"
        dest = backup_root / rel
        dest.parent.mkdir(parents=True, exist_ok=True)
        shutil.copytree(target, dest, symlinks=True)
        record["backup_rel"] = rel
    else:
        record["existed"] = False
        record["type"] = "none"
    return record


def apply_actions(
    repo: Path,
    adapters: Dict[str, Dict[str, Any]],
    selected_agents: List[str],
    actions: List[Dict[str, Any]],
    home: Path,
    state: Dict[str, Any],
    revision: str,
    mode: str,
    command: str,
) -> Optional[Path]:
    """Create backup manifest and apply planned actions atomically."""
    if not actions:
        # Ensure state tracks selected agents cleanly if revision changed with no file diffs
        updated = False
        for agent_name in selected_agents:
            if agent_name not in state.get("agents", {}):
                updated = True
        if not updated:
            return None

    ts = datetime.now(timezone.utc).strftime("%Y%m%dT%H%M%SZ")
    backup_id = f"{ts}-{command}"
    backup_root = backups_dir_for(home) / backup_id
    # Ensure unique backup id even within the same second (e.g. fast tests)
    suffix = 1
    while backup_root.exists():
        backup_id = f"{ts}-{command}-{suffix}"
        backup_root = backups_dir_for(home) / backup_id
        suffix += 1
    backup_root.mkdir(parents=True, exist_ok=True)

    # Snapshot prior state.json
    prev_state_file = state_file_for(home)
    state_existed = prev_state_file.is_file()
    if state_existed:
        shutil.copy2(prev_state_file, backup_root / "state.json.bak")

    entries: List[Dict[str, Any]] = []
    seen_paths = set()
    for idx, action in enumerate(actions):
        p = Path(action["path"] if action["kind"] == "write_instruction" else action["dst"])
        if str(p) in seen_paths:
            continue
        seen_paths.add(str(p))
        entries.append(backup_entry(backup_root, p, idx))

    manifest = {
        "backup_id": backup_id,
        "created_at": datetime.now(timezone.utc).isoformat(),
        "command": command,
        "repo_path": str(repo),
        "target_revision": revision,
        "state_existed": state_existed,
        "entries": entries,
    }
    (backup_root / "manifest.json").write_text(json.dumps(manifest, indent=2) + "\n", encoding="utf-8")

    # Apply actions
    for action in actions:
        kind = action["kind"]
        if kind == "write_instruction":
            p = Path(action["path"])
            p.parent.mkdir(parents=True, exist_ok=True)
            p.write_text(action["content"], encoding="utf-8")
        elif kind == "symlink_skill":
            dst = Path(action["dst"])
            dst.parent.mkdir(parents=True, exist_ok=True)
            if dst.is_symlink() or dst.is_file():
                dst.unlink()
            elif dst.is_dir():
                shutil.rmtree(dst)
            os.symlink(action["src"], dst)
        elif kind == "copy_skill":
            dst = Path(action["dst"])
            dst.parent.mkdir(parents=True, exist_ok=True)
            if dst.is_symlink() or dst.is_file():
                dst.unlink()
            elif dst.is_dir():
                shutil.rmtree(dst)
            shutil.copytree(action["src"], dst)
        elif kind == "remove_skill":
            dst = Path(action["dst"])
            if dst.is_symlink() or dst.is_file():
                dst.unlink()
            elif dst.is_dir():
                shutil.rmtree(dst)

    # Update deployment state
    repo_skills = list_repo_skills(repo)
    state.setdefault("agents", {})
    for agent_name in selected_agents:
        adapter = adapters[agent_name]
        instr_path = resolve_instruction_path(adapter, home)
        skills_dir = resolve_skills_dir(adapter, home)
        skill_records: Dict[str, Any] = {}
        for s in repo_skills:
            rec: Dict[str, Any] = {
                "mode": mode,
                "source": str(s.resolve()),
                "target": str(skills_dir / s.name),
            }
            if mode == "copy":
                rec["sha256"] = sha256_dir(s.resolve())
            skill_records[s.name] = rec
        state["agents"][agent_name] = {
            "installed_at": datetime.now(timezone.utc).isoformat(),
            "repo_path": str(repo),
            "pinned_revision": revision,
            "mode": mode,
            "instruction_path": str(instr_path),
            "skills_dir": str(skills_dir),
            "skills": skill_records,
            "last_backup_id": backup_id,
        }
    save_state(home, state)
    return backup_root


def cmd_install_or_sync(args: argparse.Namespace, command: str) -> int:
    repo = Path(args.repo).resolve()
    home = Path(args.home).resolve()
    os_name = detect_os()
    mode = args.mode
    if os_name == "windows" and mode == "symlink":
        print(
            "[WARN] Native Windows detected: symlinks may require Developer Mode or elevated privileges. "
            "Use --mode copy if symlink creation fails."
        )

    if is_git_dirty(repo) and not args.allow_dirty and not args.dry_run:
        raise ManagerError(
            "Refusing to deploy from a dirty Git working tree (unreviewed changes). "
            "Commit your changes first, or pass --dry-run to preview / --allow-dirty to override."
        )

    adapters = load_adapters(repo)
    if not adapters:
        raise ManagerError(f"No adapters found under {repo / 'adapters'}")

    state = load_state(home)
    raw_targets = list(getattr(args, "targets", None) or []) + list(args.agent or [])
    selected, skipped = parse_agent_selection(
        raw_targets or None, adapters, home, state, command, args.allow_uninstalled
    )
    for msg in skipped:
        print(f"[INFO] {msg}")
    if not selected:
        print("[INFO] No target agents selected or installed. Nothing to do.")
        return 0

    revision = get_git_short_revision(repo)
    full_revision = get_git_revision(repo)
    all_actions: List[Dict[str, Any]] = []
    all_conflicts: List[str] = []

    for agent_name in selected:
        actions, conflicts = plan_agent_sync(
            repo, adapters[agent_name], home, state, revision, mode
        )
        all_actions.extend(actions)
        all_conflicts.extend(conflicts)

    if all_conflicts:
        print("[ERROR] Conflicting configurations detected. No files were modified:")
        for c in all_conflicts:
            print(f"  - {c}")
        return 1

    print(
        f"[INFO] OS={os_name} | Repo={repo} | Revision={revision} ({full_revision[:12]}) | "
        f"Agents={','.join(selected)} | Mode={mode}"
    )

    if not all_actions:
        # Ensure state exists if first time with matching files
        print("[OK] Already up to date (0 changes required).")
        return 0

    for action in all_actions:
        kind = action["kind"]
        if kind == "write_instruction":
            verb = "UPDATE" if action["existed"] else "CREATE"
            print(f"  [{verb}] {action['agent']} instruction -> {action['path']}")
        elif kind == "symlink_skill":
            print(f"  [LINK]   {action['agent']} skill '{action['skill']}' -> {action['dst']}")
        elif kind == "copy_skill":
            print(f"  [COPY]   {action['agent']} skill '{action['skill']}' -> {action['dst']}")
        elif kind == "remove_skill":
            print(f"  [PRUNE]  {action['agent']} removed skill '{action['skill']}' <- {action['dst']}")

    if args.dry_run:
        print(f"[DRY-RUN] {len(all_actions)} planned action(s). No files were modified.")
        return 0

    backup_root = apply_actions(
        repo, adapters, selected, all_actions, home, state, full_revision, mode, command
    )
    print(f"[OK] Applied {len(all_actions)} action(s). Pinned to revision {revision}.")
    if backup_root:
        print(f"[OK] Backup saved at: {backup_root}")
    for agent_name in selected:
        print(f"[NOTE] {agent_name} reload: {adapters[agent_name]['reload_behavior']}")
    return 0


def cmd_rollback(args: argparse.Namespace) -> int:
    home = Path(args.home).resolve()
    bdir = backups_dir_for(home)
    if not bdir.is_dir():
        print("[INFO] No backups found.")
        return 0 if args.list else 1

    backups = sorted(p for p in bdir.iterdir() if p.is_dir() and (p / "manifest.json").is_file())
    if not backups:
        print("[INFO] No backups found.")
        return 0 if args.list else 1

    if args.list:
        print("Available backups (oldest -> newest):")
        for b in backups:
            m = json.loads((b / "manifest.json").read_text(encoding="utf-8"))
            print(
                f"  - {m['backup_id']} | created={m['created_at']} | cmd={m['command']} | "
                f"entries={len(m['entries'])}"
            )
        return 0

    if args.backup:
        target_backup = bdir / args.backup
        if not (target_backup / "manifest.json").is_file():
            raise ManagerError(f"Backup '{args.backup}' not found under {bdir}")
    else:
        target_backup = backups[-1]

    manifest = json.loads((target_backup / "manifest.json").read_text(encoding="utf-8"))
    print(f"[INFO] Rolling back backup: {manifest['backup_id']} ({manifest['created_at']})")

    for entry in manifest["entries"]:
        dst = Path(entry["path"])
        if entry["existed"]:
            print(f"  [RESTORE] {dst} ({entry['type']})")
        else:
            print(f"  [REMOVE]  {dst} (did not exist before backup)")

    if args.dry_run:
        print("[DRY-RUN] Rollback preview complete. No files were modified.")
        return 0

    for entry in manifest["entries"]:
        dst = Path(entry["path"])
        if dst.is_symlink() or dst.is_file():
            dst.unlink()
        elif dst.is_dir():
            shutil.rmtree(dst)

        if entry["existed"]:
            dst.parent.mkdir(parents=True, exist_ok=True)
            etype = entry["type"]
            if etype == "symlink":
                os.symlink(entry["symlink_target"], dst)
            elif etype == "file":
                shutil.copy2(target_backup / entry["backup_rel"], dst)
            elif etype == "dir":
                shutil.copytree(target_backup / entry["backup_rel"], dst, symlinks=True)

    sf = state_file_for(home)
    if manifest.get("state_existed") and (target_backup / "state.json.bak").is_file():
        sf.parent.mkdir(parents=True, exist_ok=True)
        shutil.copy2(target_backup / "state.json.bak", sf)
    elif sf.exists():
        sf.unlink()

    print(f"[OK] Rollback complete from {manifest['backup_id']}.")
    return 0


def cmd_status(args: argparse.Namespace) -> int:
    repo = Path(args.repo).resolve()
    home = Path(args.home).resolve()
    adapters = load_adapters(repo)
    state = load_state(home)
    head = get_git_revision(repo)
    short_head = get_git_short_revision(repo)
    dirty = is_git_dirty(repo)

    print(f"OS:           {detect_os()}")
    print(f"Repository:   {repo}")
    print(f"Git HEAD:     {short_head} ({'DIRTY' if dirty else 'clean'})")
    print(f"Repo skills:  {len(list_repo_skills(repo))}")
    print("")
    print("Agents:")
    for name, adapter in sorted(adapters.items()):
        installed, where = detect_agent_installation(adapter, home)
        deployed = state.get("agents", {}).get(name)
        print(f"  - {name} ({adapter['display_name']})")
        print(f"      Detected:   {'yes (' + str(where) + ')' if installed else 'no'}")
        if deployed:
            pinned = deployed.get("pinned_revision", "unknown")
            drift = "up-to-date" if pinned == head else f"DRIFT (deployed {pinned[:12]} vs HEAD {short_head})"
            print(f"      Deployed:   yes | mode={deployed.get('mode')} | {drift}")
            print(f"      Rules file: {deployed.get('instruction_path')}")
            skills = deployed.get("skills", {})
            broken = []
            for sname, srec in skills.items():
                t = Path(srec["target"])
                if not t.exists():
                    broken.append(sname)
            print(
                f"      Skills:     {len(skills)} managed"
                + (f" ({len(broken)} BROKEN: {', '.join(broken)})" if broken else " (all healthy)")
            )
        else:
            print("      Deployed:   no")

    bdir = backups_dir_for(home)
    backups = sorted(p.name for p in bdir.iterdir() if p.is_dir() and (p / "manifest.json").is_file()) if bdir.is_dir() else []
    print("")
    print(f"Backups:      {len(backups)}" + (f" (latest: {backups[-1]})" if backups else ""))
    return 0


def cmd_validate(args: argparse.Namespace) -> int:
    repo = Path(args.repo).resolve()
    home = Path(args.home).resolve()
    errors: List[str] = []
    warnings: List[str] = []

    def check(name: str, errs: List[str]) -> None:
        if errs:
            print(f"[FAIL] {name} ({len(errs)} issue(s))")
            for e in errs:
                print(f"       - {e}")
            errors.extend(errs)
        else:
            print(f"[PASS] {name}")

    # 1 & 2. Skill metadata validity & duplicate skill names
    meta_errs: List[str] = []
    dup_errs: List[str] = []
    seen_names: Dict[str, str] = {}
    skills = list_repo_skills(repo)
    if not skills:
        meta_errs.append("No skills found under skills/")

    for sdir in skills:
        skill_md = sdir / "SKILL.md"
        if not skill_md.is_file():
            meta_errs.append(f"{sdir.name}: missing SKILL.md")
            continue
        raw = skill_md.read_text(encoding="utf-8")
        raw_bytes = len(raw.encode("utf-8"))
        line_count = len(raw.splitlines())
        if raw_bytes > 24000:
            meta_errs.append(f"{sdir.name}/SKILL.md exceeds 24,000 byte limit ({raw_bytes} bytes)")
        if line_count > 500:
            meta_errs.append(f"{sdir.name}/SKILL.md exceeds 500 line recommended bound ({line_count} lines)")

        fm, body, fm_errs = parse_frontmatter(raw)
        for fe in fm_errs:
            meta_errs.append(f"{sdir.name}/SKILL.md: {fe}")
        if fm is None:
            continue

        sname = fm.get("name", "")
        sdesc = fm.get("description", "")
        if not sname:
            meta_errs.append(f"{sdir.name}/SKILL.md: missing frontmatter 'name'")
        else:
            if sname != sdir.name:
                meta_errs.append(f"{sdir.name}/SKILL.md: frontmatter name '{sname}' != directory '{sdir.name}'")
            if not SKILL_NAME_RE.match(sname) or len(sname) > 64:
                meta_errs.append(f"{sdir.name}/SKILL.md: invalid name '{sname}' (must be lowercase hyphenated, <=64 chars)")
            if sname in seen_names:
                dup_errs.append(f"Duplicate skill name '{sname}' in {seen_names[sname]} and {sdir.name}")
            seen_names[sname] = sdir.name

        if not sdesc:
            meta_errs.append(f"{sdir.name}/SKILL.md: missing frontmatter 'description'")
        else:
            if len(sdesc) > 1024:
                meta_errs.append(f"{sdir.name}/SKILL.md: description exceeds 1,024 chars ({len(sdesc)})")
            if not re.search(r"don['’]t use|do not use|not for", sdesc, re.IGNORECASE):
                meta_errs.append(f"{sdir.name}/SKILL.md: description missing negative trigger phrase ('Don't use...')")

        for sec in REQUIRED_SKILL_SECTIONS:
            if f"## {sec}" not in body:
                meta_errs.append(f"{sdir.name}/SKILL.md: missing required section '## {sec}'")

    check("Skill metadata & structure", meta_errs)
    check("Duplicate skill names", dup_errs)

    # 3. Missing references (internal markdown links)
    link_errs: List[str] = []
    md_files = [
        p
        for p in repo.rglob("*.md")
        if ".git" not in p.parts and "references" not in p.parts
    ]
    for md in sorted(md_files):
        text = md.read_text(encoding="utf-8")
        # Strip fenced code blocks before scanning links
        stripped = re.sub(r"```.*?```", "", text, flags=re.DOTALL)
        for match in MD_LINK_RE.finditer(stripped):
            target = match.group(1).strip()
            if not target or target.startswith(("http://", "https://", "mailto:", "#", "file://")):
                continue
            target_no_anchor = target.split("#", 1)[0]
            if not target_no_anchor:
                continue
            resolved = (md.parent / target_no_anchor).resolve()
            if not resolved.exists():
                rel_md = md.relative_to(repo).as_posix()
                link_errs.append(f"{rel_md}: broken link '{target}'")
    check("Internal markdown references", link_errs)

    # 4. Broken symlinks in repo (and installed if requested)
    sym_errs: List[str] = []
    for p in repo.rglob("*"):
        if ".git" in p.parts:
            continue
        if p.is_symlink() and not p.exists():
            sym_errs.append(f"Broken repo symlink: {p.relative_to(repo)}")
    check("Repository symlinks", sym_errs)

    # 5. Conflicting instructions & hardcoded model IDs
    conflict_errs: List[str] = []
    canonical_dirs = [repo / "core", repo / "skills", repo / "workflows", repo / "evals", repo / "adapters", repo / "docs"]
    check_files: List[Path] = []
    for root_file in ("AGENTS.md", "README.md"):
        rf = repo / root_file
        if rf.is_file():
            check_files.append(rf)
    for d in canonical_dirs:
        if d.is_dir():
            check_files.extend(p for p in d.rglob("*") if p.is_file() and p.suffix in (".md", ".json", ".tmpl"))

    for f in sorted(check_files):
        content = f.read_text(encoding="utf-8")
        for pat in HARDCODED_MODEL_PATTERNS:
            m = pat.search(content)
            if m:
                conflict_errs.append(
                    f"{f.relative_to(repo)}: hardcoded model identifier '{m.group(0)}' outside references/"
                )
        if f.suffix == ".md":
            if content.count(BEGIN_MARKER) != content.count(END_MARKER):
                conflict_errs.append(f"{f.relative_to(repo)}: unbalanced managed markers")
    check("Model-agnostic & instruction consistency", conflict_errs)

    # 6. Adapter manifests & configuration generation
    adapter_errs: List[str] = []
    adapters = load_adapters(repo)
    for req_agent in ("antigravity", "claude-code", "codex"):
        if req_agent not in adapters:
            adapter_errs.append(f"Missing required adapter '{req_agent}'")

    rev = get_git_short_revision(repo)
    for name, adapter in sorted(adapters.items()):
        for field in (
            "name",
            "display_name",
            "global_instruction_path",
            "global_skills_dir",
            "template",
            "max_instruction_bytes",
            "max_instruction_lines",
            "reload_behavior",
        ):
            if field not in adapter:
                adapter_errs.append(f"adapters/{name}/adapter.json: missing '{field}'")
        tmpl = Path(adapter["_dir"]) / adapter.get("template", "")
        if not tmpl.is_file():
            adapter_errs.append(f"adapters/{name}: missing template '{adapter.get('template')}'")
            continue
        rendered = render_adapter_instruction(repo, adapter, rev)
        if "{{" in rendered or "}}" in rendered:
            adapter_errs.append(f"adapters/{name}: unresolved template placeholder in rendered output")
        rbytes = len(rendered.encode("utf-8"))
        rlines = len(rendered.splitlines())
        if rbytes > int(adapter["max_instruction_bytes"]):
            adapter_errs.append(
                f"adapters/{name}: rendered instructions ({rbytes} bytes) exceed limit ({adapter['max_instruction_bytes']})"
            )
        if rlines > int(adapter["max_instruction_lines"]):
            adapter_errs.append(
                f"adapters/{name}: rendered instructions ({rlines} lines) exceed limit ({adapter['max_instruction_lines']})"
            )
    check("Adapter manifests & config generation", adapter_errs)

    # 7. Activation evaluation cases coverage
    eval_errs: List[str] = []
    cases_file = repo / "evals" / "cases" / "skill-activation-cases.json"
    if not cases_file.is_file():
        eval_errs.append("Missing evals/cases/skill-activation-cases.json")
    else:
        data = json.loads(cases_file.read_text(encoding="utf-8"))
        cases = data.get("cases", [])
        if not cases:
            eval_errs.append("No test cases defined in skill-activation-cases.json")
        pos_covered = set()
        neg_count = 0
        for case in cases:
            cid = case.get("id", "<missing-id>")
            for req in ("id", "prompt", "expected_activate", "must_not_activate", "rationale"):
                if req not in case:
                    eval_errs.append(f"Eval case '{cid}': missing field '{req}'")
            exp = set(case.get("expected_activate", []))
            forbid = set(case.get("must_not_activate", []))
            overlap = exp & forbid
            if overlap:
                eval_errs.append(f"Eval case '{cid}': overlapping expected & must_not_activate: {sorted(overlap)}")
            for s in exp | forbid:
                if s not in seen_names:
                    eval_errs.append(f"Eval case '{cid}': references unknown skill '{s}'")
            pos_covered.update(exp)
            if not exp:
                neg_count += 1
        missing_cov = sorted(set(seen_names.keys()) - pos_covered)
        if missing_cov:
            eval_errs.append(f"Skills lacking positive activation test case: {', '.join(missing_cov)}")
        if neg_count == 0:
            eval_errs.append("Eval cases must include at least one negative (no-activation) case")
    check("Skill activation evaluation cases", eval_errs)

    # 8. Secret leakage scan
    secret_errs: List[str] = []
    for p in sorted(repo.rglob("*")):
        if ".git" in p.parts or "__pycache__" in p.parts:
            continue
        if p.is_file():
            if p.name in FORBIDDEN_FILENAMES or p.suffix in FORBIDDEN_SUFFIXES:
                secret_errs.append(f"Forbidden credential/secret filename: {p.relative_to(repo)}")
                continue
            try:
                text = p.read_text(encoding="utf-8")
            except (UnicodeDecodeError, OSError):
                continue
            for label, pat in SECRET_PATTERNS:
                if pat.search(text):
                    secret_errs.append(f"Potential secret ({label}) found in {p.relative_to(repo)}")
    check("Secret leakage scan", secret_errs)

    # 9. Installed deployment verification (optional)
    if args.check_installed:
        inst_errs: List[str] = []
        state = load_state(home)
        for agent_name, deployed in sorted(state.get("agents", {}).items()):
            instr_path = Path(deployed["instruction_path"])
            if not instr_path.is_file():
                inst_errs.append(f"{agent_name}: missing deployed instruction file {instr_path}")
            else:
                text = instr_path.read_text(encoding="utf-8")
                if text.count(BEGIN_MARKER) != 1 or text.count(END_MARKER) != 1:
                    inst_errs.append(f"{agent_name}: corrupted managed markers in {instr_path}")
            for sname, srec in sorted(deployed.get("skills", {}).items()):
                t = Path(srec["target"])
                if not t.exists() or not (t / "SKILL.md").is_file():
                    inst_errs.append(f"{agent_name}: broken or missing deployed skill '{sname}' at {t}")
        check("Installed agent targets", inst_errs)

    if warnings:
        print("\nWarnings:")
        for w in warnings:
            print(f"  - {w}")

    if errors:
        print(f"\nValidation FAILED with {len(errors)} error(s).")
        return 1
    print("\nAll validation checks PASSED.")
    return 0


def build_parser() -> argparse.ArgumentParser:
    common = argparse.ArgumentParser(add_help=False)
    common.add_argument("--home", default=str(Path.home()), help="Override target home directory (for testing)")

    parser = argparse.ArgumentParser(description="Universal Agent Skills Repository Manager")
    parser.add_argument("--repo", default=str(default_repo_root()), help="Path to canonical agent-skills repo")

    sub = parser.add_subparsers(dest="command", required=True)

    for cmd_name in ("install", "sync"):
        p = sub.add_parser(cmd_name, parents=[common])
        p.add_argument(
            "targets",
            nargs="*",
            help="Optional target agent(s): agy|antigravity, claude|claude-code, codex, all",
        )
        p.add_argument(
            "--agent",
            action="append",
            help="Target agent(s): agy|antigravity, claude|claude-code, codex, all",
        )
        p.add_argument("--dry-run", action="store_true", help="Preview planned actions without writing files")
        p.add_argument("--mode", choices=("symlink", "copy"), default="symlink", help="Skill sync strategy")
        p.add_argument("--allow-dirty", action="store_true", help="Allow deploying from a dirty Git working tree")
        p.add_argument("--allow-uninstalled", action="store_true", help="Stage adapter even if agent is not installed")

    pv = sub.add_parser("validate", parents=[common])
    pv.add_argument("--check-installed", action="store_true", help="Also verify deployed agent files and symlinks")

    sub.add_parser("status", parents=[common])

    pr = sub.add_parser("rollback", parents=[common])
    pr.add_argument("--list", action="store_true", help="List available backups")
    pr.add_argument("--backup", help="Specific backup ID to restore (defaults to latest)")
    pr.add_argument("--dry-run", action="store_true", help="Preview rollback without modifying files")

    return parser


def main(argv: Optional[Sequence[str]] = None) -> int:
    parser = build_parser()
    args = parser.parse_args(argv)
    try:
        if args.command in ("install", "sync"):
            return cmd_install_or_sync(args, args.command)
        if args.command == "validate":
            return cmd_validate(args)
        if args.command == "status":
            return cmd_status(args)
        if args.command == "rollback":
            return cmd_rollback(args)
        raise ManagerError(f"Unsupported command: {args.command}")
    except ManagerError as exc:
        print(f"[ERROR] {exc}", file=sys.stderr)
        return 1


if __name__ == "__main__":
    sys.exit(main())
