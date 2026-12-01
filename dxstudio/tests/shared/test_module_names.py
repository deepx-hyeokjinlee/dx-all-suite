"""Canonical module names retain links, stored results and inference safeguards."""
import importlib
import json
import subprocess
from pathlib import Path
from types import SimpleNamespace

import pytest

from shared import paths
from shared.auth_policy import map_launcher_proxy
from shared.runtime_contract import ContractResult
from shared.runtime_state import RuntimeState

MODULES = [
    ("dx_app", "dxapp", "/app"),
    ("dx_stream", "dxstream", "/stream"),
    ("dx_modelzoo", "dxmodelzoo", "/zoo"),
    ("dx_compiler", "dxcompiler", "/compiler"),
    ("dx_planner", "dxedgeguide", "/planner"),
    ("dx_benchmark", "dxbenchmark", "/benchmark"),
    ("dx_monitor", "dxmonitor", "/dx_monitor"),
    ("dx_agent_dev", "dxagent", "/agent"),
    ("dx_edge", "dxcloud", "/cloud"),
]


@pytest.mark.parametrize("legacy,name,prefix", MODULES)
def test_modules_are_importable_from_their_canonical_directory(legacy, name, prefix):
    root = Path(__file__).resolve().parents[2]
    assert (root / name / "__init__.py").is_file()
    assert Path(importlib.import_module(name).__file__).parent == root / name


@pytest.mark.parametrize("legacy,name,prefix", MODULES)
def test_canonical_routes_and_existing_bookmarks_reach_the_same_module(legacy, name, prefix):
    expected = (name, "/api/status")
    assert map_launcher_proxy(f"/{name}/api/status") == expected
    assert map_launcher_proxy(prefix + "/api/status") == expected
    assert map_launcher_proxy(f"/{name}-other/api/status") is None


@pytest.mark.parametrize("legacy,name,prefix", MODULES)
def test_saved_results_and_module_state_survive_the_rename(monkeypatch, tmp_path, legacy, name, prefix):
    monkeypatch.setattr(paths, "STUDIO_ROOT", tmp_path)
    monkeypatch.delenv("DX_STUDIO_OUTPUTS", raising=False)
    for base in ("outputs", "var"):
        directory = tmp_path / base / legacy
        directory.mkdir(parents=True)
        (directory / "saved.json").write_text('{"saved": true}')
    assert (paths.outputs_dir(name) / "saved.json").read_text() == '{"saved": true}'
    assert (paths.var_dir(name, "") / "saved.json").read_text() == '{"saved": true}'


@pytest.mark.parametrize("name", ["dxapp", "dxstream", "dx_app", "dx_stream"])
def test_legacy_and_canonical_inference_modules_require_a_valid_runtime(monkeypatch, name):
    from shared.runtime_gate import module_start_policy
    monkeypatch.setattr("shared.runtime_validation.validate_module_contracts", lambda _: ContractResult(()))
    store = SimpleNamespace(load=lambda: RuntimeState())
    assert not module_start_policy(name, store).allowed


@pytest.mark.parametrize("legacy,name", [("dx_app", "dxapp"), ("dx_stream", "dxstream")])
def test_saved_agent_target_keeps_its_original_sdk_workdir(legacy, name):
    from dxagent.core.config import resolve_target
    assert resolve_target(legacy) == resolve_target(name)
    assert resolve_target(name) == (paths.SUITE_ROOT / "dx-runtime" / legacy).resolve()


@pytest.mark.parametrize("legacy,name,prefix", MODULES)
@pytest.mark.parametrize("current", [None, [], [{"role": "user", "content": "new conversation"}]])
def test_browser_chat_history_is_preserved_and_cleared_history_stays_empty(legacy, name, prefix, current):
    from tests.browser_support import resolve_node_executable
    node = resolve_node_executable()
    if not node:
        pytest.skip("Node.js unavailable")
    source = (Path(__file__).resolve().parents[2] / "shared/chat/static/chat-widget.js").read_text()
    loader = source[source.index("  function _loadHistory()"):source.index("  function _saveHistory()")]
    previous = [{"role": "user", "content": "saved conversation"}]
    entries = {"dx-chat-history-" + legacy: json.dumps(previous)}
    if current is not None:
        entries["dx-chat-history-" + name] = json.dumps(current)
    script = """
const entries = JSON.parse(process.argv[1]);
const sessionStorage = {
  getItem(key) { return Object.hasOwn(entries, key) ? entries[key] : null; },
  setItem(key, value) { entries[key] = value; },
};
let _history = [];
const _appName = process.argv[2];
""" + loader + "\n_loadHistory(); console.log(JSON.stringify({history: _history, entries}));"
    result = subprocess.run([node, "-e", script, json.dumps(entries), name], text=True, capture_output=True, check=True)
    actual = json.loads(result.stdout)
    expected = previous if current is None else current
    assert actual["history"] == expected
    assert json.loads(actual["entries"]["dx-chat-history-" + name]) == expected
    assert json.loads(actual["entries"]["dx-chat-history-" + legacy]) == previous
