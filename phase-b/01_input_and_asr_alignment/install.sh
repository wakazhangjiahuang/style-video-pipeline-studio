#!/usr/bin/env bash
set -euo pipefail
echo "[M01] Checking Python3 & ffmpeg..."
python3 --version
ffmpeg -version | head -n 1
echo "[M01] Installing faster-whisper..."
python3 -m pip install -q --upgrade faster-whisper
echo "[M01] Done."
