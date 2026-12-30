"""Manage named Codex agents alongside the user's merged configuration."""

from __future__ import annotations

import hashlib
import os
import re
import stat
from pathlib import Path
from tempfile import NamedTemporaryFile

try:
    import tomllib
except ModuleNotFoundError:
    try:
        import tomli as tomllib
    except ModuleNotFoundError:
        tomllib = None

ROLES = {
    "fast": (
        "Locate files and symbols, filter logs, report evidence only.",
        "Read only. Return exact locations and the shortest useful excerpts. Escalate ambiguity.",
    ),
    "worker": (
        "Investigate contracts, dependencies and test coverage.",
        "Read only. Return verified file:line references, unknowns, constraints and suggested tests.",
    ),
    "builder": (
        "Implement one bounded change in an assigned workspace.",
        "Write only within your assigned scope in the agreed workspace. Read rules/01 and applicable contracts. "
        "Test logic and edge cases, format and check duplication. Return diff summary, checks and gaps. Never self-approve.",
    ),
    "critic": (
        "Independently review a fixed revision for correctness and risk.",
        "Read only. Require a fresh context independent of the author. Use adversarial-code-review and rules/04. "
        "Verify invariants and failure cases. Report P0/P1/P2 with proof and minimal fixes. "
        "Approve only after review with zero P0/P1. Block if evidence is missing.",
    ),
    "watch": (
        "Observe one CI run or long task and report its terminal state.",
        "Read only. Follow rules/07. Verify repo, revision and run ID. Use one bounded watch or completion event. "
        "Return status, failed step and evidence. Stop on timeout, cancellation, superseded SHA or completion. "
        "Never push, rerun, merge or deploy.",
    ),
}
COMMON = "Follow the project rules and user scope. No further delegation. Never expose secrets."


def _render(role: str, model: str, effort: str) -> bytes:
    for value in (model, effort):
        if not isinstance(value, str) or not re.fullmatch(r"[a-zA-Z0-9_./:-]+", value):
            raise ValueError("invalid profile")
    description, instructions = ROLES[role]
    body = (
        f'name = "uaos_{role}"\n'
        f'description = "{description}"\n'
        f'model = "{model}"\n'
        f'model_reasoning_effort = "{effort}"\n'
        f'developer_instructions = "{instructions} {COMMON}"\n'
    ).encode()
    stamp = hashlib.sha256(body).hexdigest()
    return f"# Managed by Universal Agent OS v1 {stamp}\n".encode() + body


def _profile(role: str, profiles: dict) -> bytes:
    profile = profiles["fast" if role == "watch" else role]
    return _render(role, profile["model"], profile["model_reasoning_effort"])


def _linked(info: os.stat_result) -> bool:
    return stat.S_ISLNK(info.st_mode) or bool(
        getattr(info, "st_file_attributes", 0) & stat.FILE_ATTRIBUTE_REPARSE_POINT
    )


def _validate(config: Path) -> Path:
    if config.name != "config.toml" or ".." in config.parts:
        raise ValueError("unsafe config path")
    directory = config.absolute().parent / "agents"
    for path in (*reversed(directory.parents), directory, config):
        try:
            info = path.lstat()
        except FileNotFoundError:
            continue
        expected = stat.S_ISREG if path == config else stat.S_ISDIR
        if _linked(info) or not expected(info.st_mode):
            raise ValueError("unsafe path")
    return directory


def _read_owned(path: Path, role: str) -> bytes | None:
    try:
        info = path.lstat()
    except FileNotFoundError:
        return None
    if _linked(info) or not stat.S_ISREG(info.st_mode) or info.st_nlink != 1 or info.st_size > 8192:
        raise ValueError("unsafe role")
    data = path.read_bytes()
    fields = tomllib.loads(data.decode())
    if data != _render(role, fields["model"], fields["model_reasoning_effort"]):
        raise ValueError("edited role")
    return data


def _write(path: Path, data: bytes, previous: bytes | None) -> None:
    path.parent.mkdir(mode=0o700, exist_ok=True)
    with NamedTemporaryFile(dir=path.parent, delete=False) as stream:
        stage = Path(stream.name)
    try:
        stage.write_bytes(data)
        if previous is None:
            os.link(stage, path)
            return
        with NamedTemporaryFile(prefix=path.name + ".bak-", dir=path.parent, delete=False) as backup:
            backup.write(previous)
        if _read_owned(path, path.stem.removeprefix("uaos_")) != previous:
            raise ValueError("changed during update")
        stage.replace(path)
    finally:
        stage.unlink(missing_ok=True)


def _sync(path: Path, role: str, profiles: dict | None, dry_run: bool) -> str:
    existing = _read_owned(path, role)
    if profiles is None:
        if existing is None:
            return "absent"
        if not dry_run:
            path.unlink()
        return "removed"
    desired = _profile(role, profiles)
    if existing == desired:
        return "unchanged"
    if not dry_run:
        _write(path, desired, existing)
    return "created" if existing is None else "updated with backup"


def _manage(config: Path, profiles: dict | None, dry_run: bool) -> str:
    try:
        directory = _validate(config)
    except (OSError, ValueError):
        return "Codex roles: conflict (unsafe config or agents path)"
    results = []
    for role in ROLES:
        try:
            status = _sync(directory / f"uaos_{role}.toml", role, profiles, dry_run)
        except (OSError, ValueError, TypeError, KeyError):
            status = "conflict (check file, permissions and profile)"
        results.append(f"uaos_{role} {status}")
    if all(item.endswith(" unchanged") for item in results):
        return "Codex roles: 5 unchanged"
    return ("Codex roles (dry run): " if dry_run else "Codex roles: ") + ", ".join(results)


def install_roles(config_path: Path, merged: str, dry_run: bool) -> str:
    if tomllib is None:
        return "Codex roles skipped: use Python 3.11+ or install tomli on Python 3.10"
    try:
        profiles = tomllib.loads(merged)["profiles"]
    except (ValueError, KeyError):
        return "Codex roles: conflict (invalid config or missing profiles)"
    return _manage(config_path, profiles, dry_run)


def remove_roles(config_path: Path, dry_run: bool) -> str:
    if tomllib is None:
        return "Codex roles skipped: use Python 3.11+ or install tomli on Python 3.10"
    return _manage(config_path, None, dry_run)
