#!/usr/bin/env python3
"""B1: Extract millisecond timestamps with faster-whisper and check/align against ground-truth script."""
import argparse, difflib, json, re, sys

def norm(t: str) -> str:
    return re.sub(r"[\s\W_]+", "", t, flags=re.UNICODE).lower()

def fmt_srt_time(sec: float) -> str:
    ms = int(round(sec * 1000))
    h, rem = divmod(ms, 3600000)
    m, rem = divmod(rem, 60000)
    s, ms = divmod(rem, 1000)
    return f"{h:02d}:{m:02d}:{s:02d},{ms:03d}"

def align_gt_lines_to_segments(gt_text: str, segments: list) -> list:
    gt_lines = [ln.strip() for ln in re.split(r"[\n。！？!?]+", gt_text) if ln.strip()]
    if not segments:
        return []
    total_start = segments[0]["start"]
    total_end = segments[-1]["end"]
    if len(gt_lines) == len(segments):
        return [{"start": seg["start"], "end": seg["end"], "text": line} for seg, line in zip(segments, gt_lines)]
    total_chars = sum(len(x) for x in gt_lines) or 1
    cur = total_start
    aligned = []
    for line in gt_lines:
        dur = (total_end - total_start) * (len(line) / total_chars)
        aligned.append({"start": round(cur, 3), "end": round(cur + dur, 3), "text": line})
        cur += dur
    return aligned

def run(audio_path: str, script_path: str, out_json: str, out_srt: str, model_size: str = "small"):
    with open(script_path, "r", encoding="utf-8") as f:
        gt_text = f.read().strip()

    from faster_whisper import WhisperModel
    model = WhisperModel(model_size, device="cpu", compute_type="int8")
    raw_segs, info = model.transcribe(audio_path, word_timestamps=True)
    segments = []
    words = []
    for s in raw_segs:
        segments.append({"start": round(s.start, 3), "end": round(s.end, 3), "text": s.text.strip()})
        for w in (s.words or []):
            words.append({"word": w.word.strip(), "start_ms": int(round(w.start * 1000)), "end_ms": int(round(w.end * 1000))})

    asr_joined = "".join(s["text"] for s in segments)
    similarity = round(difflib.SequenceMatcher(None, norm(gt_text), norm(asr_joined)).ratio(), 4)
    aligned = align_gt_lines_to_segments(gt_text, segments)

    with open(out_srt, "w", encoding="utf-8") as f:
        for i, item in enumerate(aligned, 1):
            f.write(f"{i}\n{fmt_srt_time(item['start'])} --> {fmt_srt_time(item['end'])}\n{item['text']}\n\n")

    payload = {
        "language": info.language,
        "duration_sec": round(info.duration, 3),
        "raw_asr_similarity_to_script": similarity,
        "ground_truth_enforced": True,
        "aligned_segments": aligned,
        "word_timestamps": words
    }
    with open(out_json, "w", encoding="utf-8") as f:
        json.dump(payload, f, ensure_ascii=False, indent=2)
    print(json.dumps({"status": "ok", "srt": out_srt, "timestamps": out_json, "raw_asr_similarity": similarity}, ensure_ascii=False))

if __name__ == "__main__":
    p = argparse.ArgumentParser()
    p.add_argument("--audio", required=True)
    p.add_argument("--script", required=True)
    p.add_argument("--out-json", default="word_timestamps.json")
    p.add_argument("--out-srt", default="aligned_subtitles.srt")
    p.add_argument("--model", default="small")
    args = p.parse_args()
    run(args.audio, args.script, args.out_json, args.out_srt, args.model)
