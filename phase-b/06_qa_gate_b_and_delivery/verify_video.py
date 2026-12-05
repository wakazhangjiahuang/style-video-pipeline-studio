#!/usr/bin/env python3
"""Independent QA Gate B: verify rendered video FPS, A/V sync, loudness, and optional script diff."""
import argparse
import difflib
import json
import re
import subprocess
import sys

def normalize_text(t: str) -> str:
    return re.sub(r"[\s\W_]+", "", t, flags=re.UNICODE).lower()

def verify(video_path: str, expected_fps: float = 60.0, max_drift_ms: float = 80.0,
           script_path: str = None, srt_path: str = None) -> dict:
    probe_raw = subprocess.check_output([
        "ffprobe", "-v", "error",
        "-show_entries", "format=duration:stream=codec_type,width,height,r_frame_rate,avg_frame_rate,duration",
        "-of", "json", video_path
    ], text=True)
    probe = json.loads(probe_raw)
    v = next((s for s in probe.get("streams", []) if s.get("codec_type") == "video"), None)
    a = next((s for s in probe.get("streams", []) if s.get("codec_type") == "audio"), None)

    checks = []
    if not v:
        return {"passed": False, "error": "Missing video stream"}

    num, den = (v.get("avg_frame_rate", "0/1").split("/") + ["1"])[:2]
    actual_fps = round(float(num) / float(den), 2) if float(den) else 0.0
    checks.append({
        "name": "fps_constancy",
        "passed": abs(actual_fps - expected_fps) <= 0.5,
        "actual": actual_fps,
        "expected": expected_fps
    })

    checks.append({
        "name": "audio_stream_present",
        "passed": a is not None,
        "actual": bool(a),
        "expected": True
    })

    if a:
        v_dur = float(v.get("duration") or probe["format"]["duration"])
        a_dur = float(a.get("duration") or probe["format"]["duration"])
        drift_ms = round(abs(v_dur - a_dur) * 1000, 1)
        checks.append({
            "name": "av_sync_drift_ms",
            "passed": drift_ms <= max_drift_ms,
            "actual": drift_ms,
            "expected": f"<= {max_drift_ms} ms"
        })

    vol = subprocess.run(["ffmpeg", "-i", video_path, "-af", "volumedetect", "-f", "null", "-"],
                         capture_output=True, text=True)
    mean_m = re.search(r"mean_volume:\s*([-0-9.]+)\s*dB", vol.stderr)
    max_m = re.search(r"max_volume:\s*([-0-9.]+)\s*dB", vol.stderr)
    if mean_m and max_m:
        mean_db = float(mean_m.group(1))
        max_db = float(max_m.group(1))
        checks.append({
            "name": "loudness_range_db",
            "passed": (-20.0 <= mean_db <= -12.0) and (max_db <= -0.5),
            "actual": {"mean_db": mean_db, "max_db": max_db},
            "expected": "mean in [-20, -12] dB, peak <= -0.5 dB"
        })

    if script_path and srt_path:
        with open(script_path, "r", encoding="utf-8") as f:
            gt = normalize_text(f.read())
        with open(srt_path, "r", encoding="utf-8") as f:
            srt_lines = [ln for ln in f if not re.match(r"^(\d+$|\d{2}:\d{2}:\d{2})", ln.strip())]
        hyp = normalize_text("".join(srt_lines))
        ratio = round(difflib.SequenceMatcher(None, gt, hyp).ratio(), 4)
        checks.append({
            "name": "subtitle_ground_truth_match",
            "passed": ratio >= 0.99,
            "actual": ratio,
            "expected": ">= 0.99 (CER <= 1%)"
        })

    return {
        "video_path": video_path,
        "passed": all(c["passed"] for c in checks),
        "checks": checks
    }

def main():
    p = argparse.ArgumentParser(description="Verify rendered video against QA Gate B")
    p.add_argument("video", help="Rendered MP4 path")
    p.add_argument("--fps", type=float, default=60.0)
    p.add_argument("--max-drift-ms", type=float, default=80.0)
    p.add_argument("--script", help="Ground-truth script path")
    p.add_argument("--srt", help="Generated SRT subtitle path")
    args = p.parse_args()
    res = verify(args.video, args.fps, args.max_drift_ms, args.script, args.srt)
    print(json.dumps(res, ensure_ascii=False, indent=2))
    sys.exit(0 if res["passed"] else 1)

if __name__ == "__main__":
    main()
