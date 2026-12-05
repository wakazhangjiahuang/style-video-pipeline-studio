#!/usr/bin/env bash
set -euo pipefail
OS="$(uname -s)"
ARCH="$(uname -m)"
if [ "$OS" = "Darwin" ] && [ "$ARCH" = "arm64" ]; then
  echo "[M05] Apple Silicon macOS detected."
  if [ -x "/Applications/Editroom.app/Contents/MacOS/Editroom" ]; then
    echo "[M05] Editroom.app found! Open Editroom before connecting MCP."
  else
    echo "[M05] Editroom.app not installed yet. Download from: https://github.com/robbietilton/Editroom/releases"
  fi
else
  echo "[M05] Non-Apple-Silicon platform ($OS / $ARCH) detected. Skipping Editroom MCP cleanly (use Module 04 HyperFrames)."
fi
