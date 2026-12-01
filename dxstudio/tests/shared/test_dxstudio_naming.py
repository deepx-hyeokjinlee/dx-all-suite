"""Product naming and compatibility with settings saved before the rename."""
from pathlib import Path
import stat
from datetime import datetime
from concurrent.futures import ThreadPoolExecutor

import pytest

from shared import agent_cli, remote_access
from shared import paths
from shared.chat import config
from shared.paths import migrate_user_directory


@pytest.fixture
def user_home(monkeypatch, tmp_path):
    monkeypatch.setattr(Path, "home", lambda: tmp_path)
    monkeypatch.delenv("DX_CHAT_CONFIG_DIR", raising=False)
    monkeypatch.setenv("XDG_CONFIG_HOME", str(tmp_path / ".config"))
    return tmp_path


def test_project_and_browser_title_use_dxstudio():
    root = Path(__file__).resolve().parents[2]
    assert root.name == "dxstudio"
    assert "<title>dxstudio</title>" in (root / "launcher/static/index.html").read_text()


def test_existing_settings_are_copied_once_to_the_new_directory(user_home):
    legacy = user_home / ".dx-ai-studio"
    legacy.mkdir()
    (legacy / "chat_config.json").write_text('{"provider": "local"}')
    (legacy / "agent.json").write_text('{"agent": "codex"}')

    chat = config.get_config_path()
    assert chat == user_home / ".dxstudio/chat_config.json"
    assert chat.read_text() == (legacy / "chat_config.json").read_text()
    assert agent_cli._studio_path().read_text() == (legacy / "agent.json").read_text()
    assert stat.S_IMODE(chat.stat().st_mode) == 0o600

    config.delete_config()
    assert not config.get_config_path().exists()
    assert (legacy / "chat_config.json").exists()


def test_existing_new_settings_take_precedence(user_home):
    for name, value in ((".dx-ai-studio", "old"), (".dxstudio", "current")):
        directory = user_home / name
        directory.mkdir()
        (directory / "agent.json").write_text(value)
    assert agent_cli._studio_path().read_text() == "current"


def test_config_directory_override_is_respected(user_home, monkeypatch):
    directory = user_home / "custom"
    monkeypatch.setenv("DX_CHAT_CONFIG_DIR", str(directory))
    assert config.get_config_path() == directory / "chat_config.json"
    assert agent_cli._studio_path() == directory / "agent.json"
    assert not (user_home / ".dxstudio").exists()


def test_existing_browser_sessions_survive_the_rename(user_home):
    legacy = user_home / ".config/dx-ai-studio/sessions.json"
    store = remote_access.SessionStore(legacy)
    token, _ = store.create(user_agent="test", ip="192.0.2.1")

    path = remote_access.default_sessions_file()
    assert path == user_home / ".config/dxstudio/sessions.json"
    assert remote_access.SessionStore(path).valid(token)
    assert legacy.exists()


def test_module_startup_can_migrate_settings_concurrently(user_home):
    legacy = user_home / ".dx-ai-studio"
    legacy.mkdir()
    (legacy / "agent.json").write_text('{"agent": "codex"}')
    destination = user_home / ".dxstudio"
    with ThreadPoolExecutor(max_workers=4) as pool:
        results = list(pool.map(lambda _: migrate_user_directory(destination, legacy), range(4)))
    assert results == [destination] * 4
    assert (destination / "agent.json").read_text() == '{"agent": "codex"}'


@pytest.mark.parametrize("managed_by", ["dxstudio", "dx-ai-studio"])
def test_existing_cloud_stacks_stay_visible(managed_by):
    from dx_edge.core.aws_compile import stack_row

    row = stack_row({"StackName": "existing", "StackStatus": "CREATE_IN_PROGRESS",
                     "CreationTime": datetime(2026, 12, 1),
                     "Tags": [{"Key": "ManagedBy", "Value": managed_by}]})
    assert row and row["name"] == "existing"


@pytest.mark.parametrize("name", ["outputs", "var"])
def test_upgrade_reuses_existing_workspace_data(monkeypatch, tmp_path, name):
    root = tmp_path / "dxstudio"
    root.mkdir()
    legacy = tmp_path / "dx-ai-studio" / name
    legacy.mkdir(parents=True)
    (legacy / "existing.json").write_text('{"saved": true}')
    monkeypatch.setattr(paths, "STUDIO_ROOT", root)
    monkeypatch.delenv("DX_STUDIO_OUTPUTS", raising=False)
    if name == "outputs":
        directory = paths.outputs_dir()
    else:
        directory = paths.var_dir("", "")
    assert (directory / "existing.json").read_text() == '{"saved": true}'
