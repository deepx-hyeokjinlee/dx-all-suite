"""Studio module identifiers and compatibility with existing saved workspaces."""

MODULE_NAME_ALIASES = {
    "dx_app": "dxapp",
    "dx_stream": "dxstream",
    "dx_modelzoo": "dxmodelzoo",
    "dx_compiler": "dxcompiler",
    "dx_planner": "dxedgeguide",
    "dx_benchmark": "dxbenchmark",
    "dx_monitor": "dxmonitor",
    "dx_agent_dev": "dxagent",
    "dx_edge": "dxcloud",
}

LEGACY_MODULE_NAMES = {name: legacy for legacy, name in MODULE_NAME_ALIASES.items()}
