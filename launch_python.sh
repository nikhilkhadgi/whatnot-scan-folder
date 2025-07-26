#!/bin/bash
# Direct Python launcher (requires Python + dependencies)
cd "$(dirname "$0")"

if [ -f ".venv/bin/python" ]; then
    .venv/bin/python gui_app.py
else
    python3 gui_app.py
fi
