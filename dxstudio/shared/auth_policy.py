"""Path-based proxy mapping: launcher proxy prefix → module server id."""
from __future__ import annotations

# Launcher proxy prefix → module server id
_PROXY_PREFIX_MAP: dict[str, str] = {
    "/dxapp": "dxapp",
    "/dxstream": "dxstream",
    "/dxmodelzoo": "dxmodelzoo",
    "/dxcompiler": "dxcompiler",
    "/dxedgeguide": "dxedgeguide",
    "/dxbenchmark": "dxbenchmark",
    "/dxmonitor": "dxmonitor",
    "/dxagent": "dxagent",
    "/dxcloud": "dxcloud",
    "/app": "dxapp",
    "/stream": "dxstream",
    "/zoo": "dxmodelzoo",
    "/compiler": "dxcompiler",
    "/planner": "dxedgeguide",
    "/benchmark": "dxbenchmark",
    "/dx_monitor": "dxmonitor",
    "/agent": "dxagent",
    "/cloud": "dxcloud",
    "/chat": "shared_chat",
}


def map_launcher_proxy(path: str) -> tuple[str, str] | None:
    """Turn a launcher proxy path into (target_server_id, stripped_path)."""
    for prefix, server_id in _PROXY_PREFIX_MAP.items():
        if path == prefix:
            return server_id, "/"
        boundary = prefix + "/"
        if path.startswith(boundary):
            stripped = path[len(prefix):] or "/"
            return server_id, stripped
    return None
