#!/usr/bin/env python3
"""Validate dynamic SHOTBOOK.json structure, timeline continuity, and pacing."""
import argparse, json, sys

def validate_shotbook(path: str) -> dict:
    with open(path, "r", encoding="utf-8") as f:
        sb = json.load(f)
    errors = []
    for key in ["project_id", "style_id", "canvas", "audio", "shots"]:
        if key not in sb:
            errors.append(f"Missing required root key: {key}")
    shots = sb.get("shots", [])
    if not shots:
        errors.append("shots array must not be empty")
    prev_end = 0
    durations = []
    for idx, s in enumerate(shots):
        st, en = s.get("start_ms", -1), s.get("end_ms", -1)
        if st < 0 or en <= st:
            errors.append(f"Shot #{idx+1} ({s.get('shot_id')}): invalid range {st}..{en}")
        if idx > 0 and st < prev_end:
            errors.append(f"Shot #{idx+1} overlaps previous shot ({st} < {prev_end})")
        prev_end = en
        durations.append((en - st) / 1000.0)
    avg_sec = round(sum(durations) / len(durations), 2) if durations else 0
    return {"passed": len(errors) == 0, "shot_count": len(shots), "avg_shot_sec": avg_sec, "errors": errors}

if __name__ == "__main__":
    p = argparse.ArgumentParser()
    p.add_argument("shotbook")
    args = p.parse_args()
    res = validate_shotbook(args.shotbook)
    print(json.dumps(res, ensure_ascii=False, indent=2))
    sys.exit(0 if res["passed"] else 1)
