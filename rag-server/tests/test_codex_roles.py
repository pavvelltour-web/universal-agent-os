"""Installer regression tests using an isolated Codex home."""

import importlib.util
import tomllib
from pathlib import Path

import pytest

MODULE = Path(__file__).resolve().parents[2] / "scripts" / "codex_roles.py"
SPEC = importlib.util.spec_from_file_location("codex_roles", MODULE)
assert SPEC and SPEC.loader
roles = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(roles)

CONFIG = "".join(
    f'[profiles.{key}]\nmodel = "custom-{key}"\nmodel_reasoning_effort = "{effort}"\n'
    for key, effort in (("fast", "low"), ("worker", "medium"), ("builder", "high"), ("critic", "xhigh"))
)


def test_effective_profiles_and_retry(tmp_path):
    config = tmp_path / "config.toml"
    agents = tmp_path / "agents"
    assert "dry run" in roles.install_roles(config, CONFIG, True)
    assert not agents.exists()
    assert "conflict" not in roles.install_roles(config, CONFIG, False)
    profiles = tomllib.loads(CONFIG)["profiles"]
    for name in ("fast", "worker", "builder", "critic", "watch"):
        agent = tomllib.loads((agents / f"uaos_{name}.toml").read_text())
        assert agent["name"] == f"uaos_{name}"
        assert agent["developer_instructions"]
        assert profiles["fast" if name == "watch" else name].items() <= agent.items()
    assert roles.install_roles(config, CONFIG, False) == "Codex roles: 5 unchanged"
    assert len(list(agents.iterdir())) == 5


def test_updates_backup_and_preserve_edits(tmp_path):
    config = tmp_path / "config.toml"
    roles.install_roles(config, CONFIG, False)
    agents = tmp_path / "agents"
    fast = agents / "uaos_fast.toml"
    fast.write_text(fast.read_text() + "# user edit\n")
    watch = agents / "uaos_watch.toml"
    previous = watch.read_bytes()
    report = roles.install_roles(config, CONFIG.replace("custom-fast", "replacement"), False)
    assert "uaos_fast conflict" in report
    assert next(agents.glob("uaos_watch.toml.bak-*")).read_bytes() == previous
    assert tomllib.loads(watch.read_text())["model"] == "replacement"
    roles.remove_roles(config, True)
    assert watch.exists()
    assert "uaos_fast conflict" in roles.remove_roles(config, False)
    assert fast.read_text().endswith("# user edit\n")
    assert not watch.exists()


@pytest.mark.parametrize("filename", ["agents", "agents/uaos_fast.toml", "config.toml"])
def test_links_are_preserved(tmp_path, filename):
    link = tmp_path / filename
    link.parent.mkdir(exist_ok=True)
    try:
        link.symlink_to(tmp_path / "missing", target_is_directory=filename == "agents")
    except OSError as exc:
        pytest.skip(f"symlink unavailable: {exc}")
    for report in (
        roles.install_roles(tmp_path / "config.toml", CONFIG, False),
        roles.remove_roles(tmp_path / "config.toml", False),
    ):
        assert "conflict" in report
    assert link.is_symlink()
    assert not (tmp_path / "missing").exists()


def test_profile_errors_are_redacted_and_parser_optional(tmp_path, monkeypatch):
    config = tmp_path / "config.toml"
    invalid = CONFIG.replace("custom-critic", "invalid text")
    report = roles.install_roles(config, invalid, False)
    assert "uaos_critic conflict" in report
    assert "invalid text" not in report
    monkeypatch.setattr(roles, "tomllib", None)
    assert "tomli" in roles.install_roles(config, CONFIG, False)
    assert "tomli" in roles.remove_roles(config, False)


@pytest.mark.parametrize("old, new", [("custom-builder", "new-builder"), ("high", "low")])
def test_manual_model_or_effort_change_is_preserved(tmp_path, old, new):
    config = tmp_path / "config.toml"
    roles.install_roles(config, CONFIG, False)
    file = tmp_path / "agents/uaos_builder.toml"
    original = file.read_bytes()
    edited = original.replace(old.encode(), new.encode())
    assert edited != original
    file.write_bytes(edited)
    assert "uaos_builder conflict" in roles.install_roles(config, CONFIG, False)
    assert file.read_bytes() == edited
    assert "uaos_builder conflict" in roles.remove_roles(config, False)
    assert file.read_bytes() == edited
