#!/usr/bin/env bash
set -euo pipefail
# 8GB RAM safety rule: render strictly ONE composition at a time; prefer 2D CSS/Canvas
COMP_DIR="${1:-./starter_composition}"
OUT_MP4="${2:-./output_60fps.mp4}"
echo "[M04] Rendering $COMP_DIR -> $OUT_MP4 (serial mode)..."
(cd "$COMP_DIR" && npx -y hyperframes@latest render -o "$OUT_MP4")
echo "[M04] Render complete: $OUT_MP4"
