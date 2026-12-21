#!/usr/bin/env bash
set -euo pipefail
python -m venv .venv
source .venv/bin/activate
export PIP_NO_CACHE_DIR=1 CMAKE_BUILD_PARALLEL_LEVEL=2
python -m pip install --upgrade pip
python -m pip install torch torchvision --index-url https://download.pytorch.org/whl/cpu
python -m pip install -r requirements.txt
python -m pytest -q
