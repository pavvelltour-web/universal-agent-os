"""Run the actual Lite entry point with a disposable home on every CI platform."""

import os
import subprocess
import sys
import tomllib
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
WINDOWS = sys.platform == "win32"


def _run(home: Path, *flags: str) -> str:
    env = dict(
        os.environ,
        USERPROFILE=str(home),
        HOME=str(home),
        AGENT_OS_ROOT=str(home / "agent-os"),
        PYTHONUTF8="1",
        PYTHONDONTWRITEBYTECODE="1",
    )
    if WINDOWS:
        cmd = [
            "pwsh",
            "-NoProfile",
            "-NonInteractive",
            "-Command",
            "if ($HOME -ne $env:USERPROFILE) { throw 'Unsafe test home' }; "
            "& ./scripts/install.ps1 -Profile lite -Targets codex " + " ".join(flags),
        ]
    else:
        cmd = ["bash", "scripts/install.sh", "--profile", "lite", "--targets", "codex", *flags]
    return subprocess.run(cmd, cwd=ROOT, env=env, capture_output=True, check=True, timeout=90).stdout.decode("utf-8")


def test_lite_install_and_reinstall(tmp_path: Path) -> None:
    home = tmp_path.resolve() / "new home"
    home.mkdir()
    _run(home, "-DryRun" if WINDOWS else "--dry-run")
    codex = home / ".codex"
    assert not codex.exists()
    _run(home, "-NoCodexConfig" if WINDOWS else "--no-codex-config")
    assert not (codex / "config.toml").exists()
    assert not (codex / "agents").exists()
    config = codex / "config.toml"
    config.write_text('model = "chosen-model"\n', encoding="utf-8")
    _run(home)
    assert (codex / "AGENTS.md").is_file()
    assert next(codex.glob("config.toml.bak-*")).read_text() == 'model = "chosen-model"\n'
    settings = tomllib.loads(config.read_text())
    assert settings["model"] == "chosen-model"
    assert "universal-agent-rag" not in settings["mcp_servers"]
    assert len(list((codex / "agents").glob("uaos_*.toml"))) == 5
    assert "Codex roles: 5 unchanged" in _run(home)
    assert len(list(codex.glob("config.toml.bak-*"))) == 1
