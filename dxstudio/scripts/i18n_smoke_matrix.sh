#!/usr/bin/env bash
# Full i18n smoke: static/runtime gates + matrix coverage + optional browser audit.
set -euo pipefail

ROOT="$(cd "$(dirname "$0")/.." && pwd)"
cd "$ROOT"

PY="${VENV_PYTHON:-$ROOT/.venv/bin/python}"
[ -x "$PY" ] || PY=python3

echo "== Static + runtime i18n gate =="
bash scripts/i18n_audit_gate.sh

echo ""
echo "== Module runtime refresh contracts =="
"$PY" -m pytest \
  tests/dxapp/test_runtime_lang_refresh.py \
  tests/dxstream/test_runtime_lang_refresh.py \
  tests/dxcompiler/test_runtime_lang_refresh.py \
  tests/dxmodelzoo/test_runtime_lang_refresh.py \
  tests/dxbenchmark/test_runtime_lang_refresh.py \
  tests/dxedgeguide/test_runtime_lang_refresh.py \
  tests/dxagent/test_runtime_lang_refresh.py \
  tests/dxcloud/test_ui.py \
  tests/launcher/test_runtime_lang_refresh_contracts.py \
  tests/shared/test_lang_refresh_contracts.py \
  tests/shared/test_chat_runtime_lang_refresh.py \
  tests/i18n_audit/test_smoke_matrix_coverage.py \
  -q --tb=short

echo ""
echo "== Optional Playwright browser audit =="
bash scripts/i18n_browser_audit.sh

echo ""
echo "Manual checklist: tools/i18n_audit/browser_matrix.py::COPY_AUDIT_STATES"
echo "  14 states × 6 locales = 84 UI spot-checks"
