#!/usr/bin/env bash
set -euo pipefail
source .venv/bin/activate
export STREAMLIT_SERVER_HEADLESS=true HF_HUB_DISABLE_XET=1 PYTHONUNBUFFERED=1
nohup python start.py > /tmp/doclens.log 2>&1 < /dev/null &
pid=$!
for i in {1..60}; do
  kill -0 "$pid" || { cat /tmp/doclens.log; exit 1; }
  if curl -fsS http://127.0.0.1:8501/_stcore/health >/dev/null 2>&1; then
    nohup python .devcontainer/probe.py > /tmp/doclens-check.log 2>&1 < /dev/null &
    echo "DocLens: port 8501. Model test: /tmp/doclens-check.log"
    exit 0
  fi
  sleep 1
done
cat /tmp/doclens.log
exit 1
