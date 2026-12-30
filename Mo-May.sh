#!/usr/bin/env bash
set -e
cd "$(dirname "$0")"
if [ ! -x .venv/bin/python ]; then python3 -m venv .venv; fi
.venv/bin/python -c 'import PIL,numpy,scipy,mcp,pypdf' || .venv/bin/python -m pip install -r requirements-studio.txt
.venv/bin/python may.py doctor
if [ "$#" -eq 0 ]; then exec .venv/bin/python may.py ui; fi
exec .venv/bin/python may.py render "$1" --quality preview
