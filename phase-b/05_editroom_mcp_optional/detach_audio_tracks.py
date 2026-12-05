#!/usr/bin/env python3
"""Detach audio into standalone WAV track to prevent Editroom multi-cursor audio-drop bug."""
import argparse, subprocess

if __name__ == "__main__":
    p = argparse.ArgumentParser()
    p.add_argument("video")
    p.add_argument("--out", default="detached_audio.wav")
    args = p.parse_args()
    subprocess.run(["ffmpeg", "-y", "-i", args.video, "-vn", "-acodec", "pcm_s16le", "-ar", "48000", "-ac", "2", args.out], check=True)
    print(f"Detached audio -> {args.out}")
