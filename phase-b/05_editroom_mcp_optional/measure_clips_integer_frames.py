#!/usr/bin/env python3
"""Measure exact clip durations and snap to integer frames to prevent Editroom 1-frame transition errors."""
import argparse, json, math, subprocess

def measure(paths: list, target_fps: int = 60) -> list:
    out = []
    for p in paths:
        raw = subprocess.check_output([
            "ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "json", p
        ], text=True)
        dur = float(json.loads(raw)["format"]["duration"])
        snapped_frames = math.floor(dur * target_fps)
        snapped_sec = round(snapped_frames / target_fps, 6)
        out.append({"path": p, "raw_sec": round(dur, 6), "snapped_frames": snapped_frames, "snapped_sec": snapped_sec})
    return out

if __name__ == "__main__":
    p = argparse.ArgumentParser()
    p.add_argument("clips", nargs="+")
    p.add_argument("--fps", type=int, default=60)
    args = p.parse_args()
    print(json.dumps(measure(args.clips, args.fps), ensure_ascii=False, indent=2))
