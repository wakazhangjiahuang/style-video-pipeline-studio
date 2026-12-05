#!/usr/bin/env python3
"""Extract keyframes at fixed intervals into qa_frames/ to visually check eye-zone & bottom subtitle safe margins."""
import argparse, os, subprocess

if __name__ == "__main__":
    p = argparse.ArgumentParser()
    p.add_argument("video")
    p.add_argument("--out-dir", default="./qa_frames")
    p.add_argument("--every-sec", type=float, default=2.5)
    args = p.parse_args()
    os.makedirs(args.out_dir, exist_ok=True)
    subprocess.run([
        "ffmpeg", "-y", "-i", args.video,
        "-vf", f"fps=1/{args.every_sec}",
        os.path.join(args.out_dir, "frame_%03d.jpg")
    ], check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    frames = sorted(os.listdir(args.out_dir))
    print(f"Extracted {len(frames)} safety frames into {args.out_dir}")
