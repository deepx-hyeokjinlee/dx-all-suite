from shared.auth_policy import map_launcher_proxy


def test_launcher_proxy_prefixes_map_to_module_ids():
    assert map_launcher_proxy("/dxapp/api/health") == ("dxapp", "/api/health")
    assert map_launcher_proxy("/dxapp") == ("dxapp", "/")
    assert map_launcher_proxy("/dxstream/") == ("dxstream", "/")
    assert map_launcher_proxy("/dxmodelzoo/static/app.js") == ("dxmodelzoo", "/static/app.js")
    assert map_launcher_proxy("/dxcompiler/api/health") == ("dxcompiler", "/api/health")
    assert map_launcher_proxy("/dxedgeguide/api/status") == ("dxedgeguide", "/api/status")
    assert map_launcher_proxy("/dxbenchmark/api/health") == ("dxbenchmark", "/api/health")
    assert map_launcher_proxy("/chat/api/messages") == ("shared_chat", "/api/messages")
    assert map_launcher_proxy("/dxmonitor/api/system_info") == ("dxmonitor", "/api/system_info")


def test_non_proxy_paths_do_not_map():
    assert map_launcher_proxy("/") is None
    assert map_launcher_proxy("/static/launcher.js") is None
    assert map_launcher_proxy("/application/api/health") is None
