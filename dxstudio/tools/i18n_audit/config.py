from __future__ import annotations

from pathlib import PurePosixPath

LANGUAGES = ("en", "ja", "ko", "es", "zh-CN", "zh-TW")
DISPLAY_ORDER = ("EN", "JA", "KO", "ES", "简", "繁")

MODULES = {
    "launcher": ("launcher",),
    "dxapp": ("dxapp",),
    "dxstream": ("dxstream",),
    "dxmodelzoo": ("dxmodelzoo",),
    "dxcompiler": ("dxcompiler",),
    "dxedgeguide": ("dxedgeguide",),
    "dxbenchmark": ("dxbenchmark",),
    "dxmonitor": ("dxmonitor",),
    "dxagent": ("dxagent",),
    "dxcloud": ("dxcloud",),
    "shared": ("shared",),
}

SOURCE_EXTENSIONS = (".html", ".js", ".json", ".py")

BRAND_TERMS = {
    "dxstudio",
    "dxapp",
    "dxstream",
    "dxmodelzoo",
    "dxcompiler",
    "dxedgeguide",
    "dxbenchmark",
    "dxmonitor",
    "dxagent",
    "dxcloud",
    "DX All Suite",
    "DX Runtime",
    "DX Firmware",
    "DXNN SDK",
    "ModelZoo",
    "dxedgeguide",
    "NPU",
    "SDK",
    "DX-M1",
    "DX-H1",
    "GStreamer",
    "WebRTC",
    "OpenCV",
    "Netron",
}

_EXCLUDED_PARTS = {
    ".git",
    "__pycache__",
    ".pytest_cache",
    "node_modules",
    "tests",
    "dc_dx_studio",
    ".venv",
    ".venv-i18n-audit",
    "venv",
    "site-packages",
}

_EXCLUDED_PREFIXES = (
    # Run artifacts, not product source (.gitignore; shared/paths.py var_dir() / outputs_dir()):
    # acceptance evidence, compile summaries and inference results written while Studio runs.
    "var/",
    "outputs/",
    "docs/superpowers/reports/",
    "docs/site/",
    "tools/data/",
    "shared/static/vendor/mermaid.min.js",
    "CHECKLIST.html",
    "dxmodelzoo/data/generated_catalog.json",
    "dxmodelzoo/data/generated_catalog.cache.json",
    "dxmodelzoo/data/sync_report.json",
    "dxmodelzoo/data/metadata_sync_config.json",
)


def is_excluded_path(rel_path: str) -> bool:
    if any(rel_path.startswith(prefix) for prefix in _EXCLUDED_PREFIXES):
        return True
    parts = set(PurePosixPath(rel_path).parts)
    return bool(parts & _EXCLUDED_PARTS) or rel_path.endswith(".pyc")
