#!/usr/bin/env python3
"""B3: Mix voiceover + BGM with automatic sidechain ducking and -16 LUFS normalization via ffmpeg."""
import argparse, subprocess

def mix(voice: str, bgm: str, out_audio: str, bgm_vol: float = 0.22):
    filt = (
        f"[1:a]aloop=loop=-1:size=2e+09,volume={bgm_vol}[bg];"
        f"[bg][0:a]sidechaincompress=threshold=0.03:ratio=6:attack=25:release=250[ducked];"
        f"[0:a][ducked]amix=inputs=2:duration=first:dropout_transition=2,loudnorm=I=-16:TP=-1.5:LRA=11[out]"
    )
    subprocess.run([
        "ffmpeg", "-y", "-i", voice, "-i", bgm,
        "-filter_complex", filt, "-map", "[out]",
        "-c:a", "aac", "-b:a", "192k", "-ar", "48000", out_audio
    ], check=True)
    print(f"Mixed & ducked audio written to {out_audio}")

if __name__ == "__main__":
    p = argparse.ArgumentParser()
    p.add_argument("--voice", required=True)
    p.add_argument("--bgm", required=True)
    p.add_argument("--out", default="mixed_audio.m4a")
    args = p.parse_args()
    mix(args.voice, args.bgm, args.out)
