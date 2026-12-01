"""i18n Contracts — Module Language Bridges.

Validates:
- Module language bridge integration (postMessage or DXI18n.onLangChange hook)
- No Korean default fallback in critical modules
- CSS/HTML language marker updates via shared/i18n.js or module-local code
- Hardcoded visible text remediation (Critical/High)
"""
import re
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parent.parent.parent
REQUIRED_LANGS = {"en", "ko", "ja", "zh-CN", "zh-TW"}
BRAND_ALLOWLIST = {
    "dxstudio": "official product name",
    "dxapp": "official product name",
    "dxstream": "official product name",
    "DX Sandbox": "official product name",
    "dxmodelzoo": "official product name",
    "dxcompiler": "official product name",
    "dxedgeguide": "official product name",
    "dxbenchmark": "official product name",
    "dxmonitor": "official product name",
    "SDK Library": "official product/documentation feature name",
}
MODULE_BRIDGE_FILES = {
    "dxapp": ["dxapp/static/js/lang-refresh.js"],
    "dxstream": ["dxstream/static/js/stream-lang-refresh.js"],
    "dxmodelzoo": ["dxmodelzoo/static/js/i18n.js"],
    "dxcompiler": ["dxcompiler/static/js/compiler-i18n.js"],
    "dxedgeguide": ["dxedgeguide/static/js/i18n.js"],
    "dxbenchmark": ["dxbenchmark/static/js/app.js"],
    "dxmonitor": ["dxmonitor/static/js/i18n.js", "dxmonitor/static/js/dashboard.js"],
    "dxagent": ["dxagent/static/js/console.js"],
}
SHARED_I18N = "shared/static/i18n.js"



def _read(relpath: str) -> str:
    """Read a file relative to project root."""
    p = ROOT / relpath
    if not p.exists():
        pytest.skip(f"File not found: {relpath}")
    return p.read_text(encoding="utf-8")


def _read_module_source(module: str) -> str:
    """Read all bridge files for a module, concatenated."""
    parts = []
    for f in MODULE_BRIDGE_FILES[module]:
        parts.append(_read(f))
    return "\n".join(parts)


def test_planner_i18n_js_has_commas_before_spanish_entries():
    source = _read("dxedgeguide/static/js/i18n.js")
    missing = re.findall(r"'zh-TW':\s*'(?:\\.|[^'\\])*'\s*\n\s*es:", source)
    assert not missing, missing[:5]


def test_about_deepx_inline_t_maps_include_spanish():
    source = _read("launcher/static/about-deepx.js")
    missing = []
    for match in re.finditer(r"T\(\{(?P<body>.*?)\}\)", source, re.S):
        body = match.group("body")
        if not re.search(r"(?:^|[\s,])(?:'es'|\"es\"|es)\s*:", body):
            line_no = source[:match.start()].count("\n") + 1
            missing.append(line_no)
    assert not missing, f"about-deepx.js T() maps missing es at lines: {missing}"


def test_about_nav_initial_labels_are_not_korean_only():
    html = _read("launcher/static/index.html")
    expected = {
        "aboutCompany": "Company",
        "aboutTech": "Technology",
        "aboutProducts": "Products",
        "aboutInvestment": "Awards",
        "aboutPartners": "Partners",
        "aboutNews": "News",
    }
    for section, label in expected.items():
        pattern = (
            rf'<a[^>]+class="about-nav-tab"[^>]+data-section="{section}"'
            rf'[^>]*>\s*{re.escape(label)}\s*</a>'
        )
        assert re.search(pattern, html), (
            f"{section}: initial label must be English before JSON/i18n load"
        )


def test_sdk_library_brand_subtitle_has_spanish():
    source = _read("launcher/static/sdk-library.js")
    mount = re.search(r"DXBrand\.mount\(\{(?P<body>.*?)\n\s*\}\);", source, re.S)
    assert mount, "SDK Library must mount DXBrand"
    subtitle = re.search(r"subtitle:\s*\{(?P<body>.*?)\n\s*\}", mount.group("body"), re.S)
    assert subtitle, "SDK Library DXBrand subtitle map missing"
    assert re.search(r"(?:^|[\s,])(?:'es'|\"es\"|es)\s*:", subtitle.group("body")), (
        "SDK Library DXBrand subtitle map must define es"
    )


@pytest.mark.parametrize(
    ("lang", "expected"),
    [
        ("en", "Please check API settings"),
        ("ko", "채팅 설정"),
        ("ja", "チャット設定"),
        ("es", "configuración"),
        ("zh-CN", "聊天设置"),
        ("zh-TW", "聊天設定"),
    ],
)
def test_shared_chat_error_response_supports_six_languages(lang, expected):
    from shared.chat.engine import ChatEngine

    text = "".join(ChatEngine("dxapp")._error_response("Boom", "detail", lang=lang))
    assert expected in text


@pytest.mark.parametrize(
    "template",
    [
        "dxcompiler/templates/base.html",
        "dxbenchmark/templates/index.html",
        "dxmonitor/templates/index.html",
        "dxedgeguide/templates/index.html",
    ],
)
def test_release_module_templates_start_with_english_lang(template):
    html = _read(template)
    assert re.search(r"<html[^>]+lang=[\"']en[\"']", html), template


def _read_module_with_shared(module: str) -> str:
    """Read module bridge files + shared i18n (all modules load it)."""
    parts = [_read_module_source(module)]
    shared = ROOT / SHARED_I18N
    if shared.exists():
        parts.append(shared.read_text(encoding="utf-8"))
    return "\n".join(parts)



class TestModuleBridgePatterns:
    """Each module must have language bridge integration."""

    @pytest.mark.parametrize("module", list(MODULE_BRIDGE_FILES.keys()))
    def test_module_has_lang_change_handling(self, module):
        """Module must handle dx-lang-change (via shared i18n or own listener)."""
        source = _read_module_with_shared(module)
        assert "dx-lang-change" in source, (
            f"{module}: no dx-lang-change handling found in module or shared i18n"
        )

    @pytest.mark.parametrize("module", list(MODULE_BRIDGE_FILES.keys()))
    def test_module_has_message_listener(self, module):
        """Module (+ shared i18n) must have addEventListener('message')."""
        source = _read_module_with_shared(module)
        assert (
            "addEventListener('message'" in source
            or 'addEventListener("message"' in source
        ), f"{module}: no message event listener"

    @pytest.mark.parametrize("module", list(MODULE_BRIDGE_FILES.keys()))
    def test_module_reads_localstorage_lang(self, module):
        """Module (+ shared i18n) must read localStorage dx-lang."""
        source = _read_module_with_shared(module)
        assert (
            "localStorage.getItem('dx-lang')" in source
            or 'localStorage.getItem("dx-lang")' in source
            or "localStorage.getItem(STORAGE_KEY)" in source
        ), f"{module}: no localStorage dx-lang read"

    @pytest.mark.parametrize("module", list(MODULE_BRIDGE_FILES.keys()))
    def test_module_has_local_refresh_hook(self, module):
        """Module must register a local refresh hook for language changes."""
        source = _read_module_source(module)
        has_hook = (
            "DXI18n.onLangChange" in source
            or "_DX_I18N_CALLBACKS.push(" in source
            or "dx-lang-change" in source
            or "refreshLanguage" in source
        )
        assert has_hook, (
            f"{module}: no local language change hook "
            "(DXI18n.onLangChange, _DX_I18N_CALLBACKS.push(...), or dx-lang-change listener)"
        )

    @pytest.mark.parametrize("module", ["dxapp", "dxmodelzoo", "dxstream"])
    def test_module_has_own_message_listener(self, module):
        """Modules with own postMessage handling or DXI18n.onLangChange must have local bridge."""
        source = _read_module_source(module)
        has_local_bridge = (
            "addEventListener('message'" in source
            or 'addEventListener("message"' in source
            or "DXI18n.onLangChange" in source
            or "dx-lang-change" in source
        )
        assert has_local_bridge, (
            f"{module}: no module-local language bridge (message listener or DXI18n.onLangChange)"
        )



class TestNoKoreanDefaults:
    """Critical: modules must not default to Korean."""

    def test_dx_stream_does_not_default_to_korean(self):
        source = _read("dxstream/static/js/stream-app.js") + _read("dxstream/static/js/tutorial.js")
        assert "|| 'ko'" not in source, (
            "dxstream defaults to Korean — must use 'en'"
        )
        assert '|| "ko"' not in source, (
            "dxstream defaults to Korean — must use 'en'"
        )

    def test_dx_benchmark_tutorial_does_not_default_to_korean(self):
        source = _read("dxbenchmark/static/js/tutorial.js")
        assert "|| 'ko'" not in source, (
            "dxbenchmark tutorial defaults to Korean — must use 'en'"
        )
        assert '|| "ko"' not in source, (
            "dxbenchmark tutorial defaults to Korean — must use 'en'"
        )

    def test_dx_benchmark_i18n_does_not_default_to_korean(self):
        source = _read("dxbenchmark/static/js/i18n.js")
        assert "|| 'ko'" not in source, (
            "dxbenchmark i18n defaults to Korean — must use 'en'"
        )
        assert '|| "ko"' not in source, (
            "dxbenchmark i18n defaults to Korean — must use 'en'"
        )

    def test_shared_tutorial_init_does_not_default_to_korean(self):
        source = _read("shared/static/tutorial-init.js")
        assert "|| 'ko'" not in source, (
            "shared/tutorial-init.js defaults to Korean — must use 'en'"
        )
        assert '|| "ko"' not in source, (
            "shared/tutorial-init.js defaults to Korean — must use 'en'"
        )



class TestCSSLanguageMarkers:
    """Modules using CSS language classes must update html lang and body classes."""

    def test_shared_i18n_updates_html_and_body_markers(self):
        """shared/i18n.js (loaded by all modules) must set documentElement.lang and body classes."""
        source = _read(SHARED_I18N)
        assert "document.documentElement.lang" in source or "documentElement.lang" in source, (
            "shared/i18n.js does not set document.documentElement.lang"
        )
        assert "classList.remove('lang-'" in source or 'classList.remove("lang-"' in source or "classList.remove('lang-' +" in source, (
            "shared/i18n.js does not remove lang- classes from body"
        )
        assert "classList.add('lang-'" in source or 'classList.add("lang-"' in source or "classList.add('lang-' +" in source, (
            "shared/i18n.js does not add lang- classes to body"
        )

    def test_dx_stream_language_helper_returns_plain_text(self):
        """DXStream._L returns the text for the chosen language only.

        Five per-language <span>s toggled by CSS would leak raw HTML into toasts and confirm dialogs, which use
        textContent, and a language without a span would show blank."""
        source = _read("dxstream/static/js/stream-app.js")
        body = source[source.index("_L: function("):]
        body = body[: body.index("}") + 1]
        assert "class=\"ko\"" not in body and "<span" not in body
        assert "es" in body.split(")")[0], "_L 은 여섯째 인자로 스페인어를 받는다"


class TestNoHardcodedCriticalText:
    """Critical hardcoded UI text must use i18n wrappers."""

    def test_dx_monitor_dashboard_uses_i18n_for_labels(self):
        """Dashboard status labels should use T() or statusLabel() not raw strings."""
        source = _read("dxmonitor/static/js/dashboard.js")
        # statusLabel function should exist for translatable labels
        assert "statusLabel(" in source or "T(" in source or "_t(" in source, (
            "dxmonitor dashboard has no i18n function calls for status labels"
        )

    def test_dx_benchmark_app_uses_i18n(self):
        """BenchApp empty states should use _t() or T()."""
        source = _read("dxbenchmark/static/js/app.js")
        assert "_t(" in source or "T(" in source, (
            "dxbenchmark app.js has no i18n function for user-visible text"
        )
