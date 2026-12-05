#!/usr/bin/env bash
set -euo pipefail
MP4="${1:?Usage: deliver_and_commit.sh <output.mp4> [script.md] [subtitles.srt]}"
SCRIPT="${2:-}"
SRT="${3:-}"
DIR="$(dirname "$0")"

if [ -n "$SCRIPT" ] && [ -n "$SRT" ]; then
  python3 "$DIR/verify_video.py" "$MP4" --script "$SCRIPT" --srt "$SRT"
else
  python3 "$DIR/verify_video.py" "$MP4"
fi

python3 "$DIR/extract_safety_frames.py" "$MP4" --out-dir ./qa_frames
echo "[M06] QA Gate B PASSED. Ready for final human review & git commit."
