#!/usr/bin/env bash
# Запуск GUI PyJHora V5 (PyQt6).
# Використовує venv з форку ~/Проекти/PyJHora (якщо є), інакше створює власний.
#
# New file of the Ukrainian localisation fork of PyJHora (see FORK.md at the
# repository root); copyright (C) 2026 Vadim Marenko. Same licence as PyJHora:
# GNU Affero General Public License v3 or later, see LICENSE.
set -euo pipefail

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
PROJECT_ROOT="$(cd "$SCRIPT_DIR/../.." && pwd)"

SHARED_PY="$HOME/Проекти/PyJHora/src/jhora/.venv/bin/python"
VENV_DIR="$SCRIPT_DIR/.venv"

if [ -x "$SHARED_PY" ]; then
    PY="$SHARED_PY"
else
    PY="$VENV_DIR/bin/python"
    if [ ! -d "$VENV_DIR" ]; then
        echo "Створюю $VENV_DIR ..."
        python3 -m venv "$VENV_DIR"
    fi
    if ! "$PY" -c "import PyQt6, swisseph, dateutil" >/dev/null 2>&1; then
        echo "Встановлюю залежності (може зайняти кілька хвилин)..."
        "$VENV_DIR/bin/pip" install -r "$PROJECT_ROOT/requirements-web.txt" PyQt6==6.7.1 pyqtgraph
    fi
fi

cd "$PROJECT_ROOT"
export PYTHONPATH="$PROJECT_ROOT/src${PYTHONPATH:+:$PYTHONPATH}"
exec "$PY" -m jhora.ui.horo_chart_tabs "$@"
