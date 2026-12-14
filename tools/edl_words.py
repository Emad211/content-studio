"""Map transcript words onto the EDITED timeline (so captions and graphics land on the right frame).

Usage:  python tools/edl_words.py EDL.json TRANSCRIPT.json [--out words_out.json] [--max-words 3]
Writes JSON: {duration, segments:[{in,out,start,end}], words:[{text,start,end}], groups:[{text,start,end,words:[..]}]}
- start/end are seconds on the output timeline; words outside every kept segment are dropped.
- groups = caption phrases of 1..max-words words, split also on pauses > 0.35 s and at sentence ends.
- 'audio_event' tokens (laughs) and the speaker tag word are skipped.
"""
import argparse, json, re

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("edl"); ap.add_argument("transcript"); ap.add_argument("--out"); ap.add_argument("--max-words", type=int, default=3)
    a = ap.parse_args()
    E = json.load(open(a.edl, encoding="utf-8")); T = json.load(open(a.transcript, encoding="utf-8"))
    segs, t = [], 0.0
    for s in E["segments"]:
        sp = s.get("speed", 1.0); d = (s["out"] - s["in"]) / sp
        segs.append({"in": s["in"], "out": s["out"], "start": round(t, 3), "end": round(t + d, 3), "speed": sp}); t += d
    words = []
    for w in T["words"]:
        if w["type"] != "word" or re.match(r"^\[.*\]$", w["text"].strip()): continue
        for s in segs:
            if w["start"] >= s["in"] - 0.01 and w["end"] <= s["out"] + 0.03:
                words.append({"text": w["text"].strip(), "start": round(s["start"] + (w["start"] - s["in"]) / s["speed"], 3),
                              "end": round(s["start"] + (min(w["end"], s["out"]) - s["in"]) / s["speed"], 3)}); break
    groups, cur = [], []
    def flush():
        if cur:
            groups.append({"text": " ".join(x["text"] for x in cur), "start": cur[0]["start"], "end": cur[-1]["end"], "words": [dict(x) for x in cur]}); cur.clear()
    for k, w in enumerate(words):
        cur.append(w)
        gap = words[k + 1]["start"] - w["end"] if k + 1 < len(words) else 9
        if len(cur) >= a.max_words or gap > 0.35 or re.search(r"[.!?؟،,]$", w["text"]): flush()
    flush()
    # a group stays visible until the next one starts (max 0.6 s of tail) so captions never flicker
    for i, g in enumerate(groups):
        nxt = groups[i + 1]["start"] if i + 1 < len(groups) else g["end"] + 0.6
        g["hold_until"] = round(min(nxt, g["end"] + 0.6), 3)
    out = {"duration": round(t, 3), "segments": segs, "words": words, "groups": groups}
    path = a.out or a.edl.replace(".json", ".words.json")
    json.dump(out, open(path, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    print("output %.2fs, %d words, %d caption groups -> %s" % (t, len(words), len(groups), path))

if __name__ == "__main__":
    main()
