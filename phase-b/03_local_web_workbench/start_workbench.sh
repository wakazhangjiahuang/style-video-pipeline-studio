#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")"
echo "Starting Local-First Workbench at http://127.0.0.1:8787 ..."
python3 server.py
