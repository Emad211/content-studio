"""transcript.json -> candidate cuts: fillers, long pauses, restarted/repeated takes. Output = a proposal
(cuts.json), NOT a decision; the editor (Claude) reviews it against the story before building edl.json.

Usage:  python tools/cut_plan.py DIR/transcript.json [--pause 0.5] [--keep-pause 0.25] [--fillers um,uh,...]
cuts.json: {cuts:[{start,end,reason,text}], keep:[[start,end],...], saved_s}
Rules (editing-params.md): pad before word 0.02 s, after 0.04 s; pauses > --pause shortened to --keep-pause.
Filler lists: English defaults + Persian (اوم, ام, اِ, خب... only as standalone hesitation tokens).
"""
import argparse, json, os, re

EN = {"um", "uh", "umm", "uhh", "er", "erm", "hmm", "ah", "eh"}
FA = {"اوم", "اام", "امم", "ام", "اِم", "اِ", "ای", "اهم", "هوم"}

def norm(t): return re.sub(r"[^\w؀-ۿ]+", "", t.lower())

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("transcript"); ap.add_argument("--pause", type=float, default=0.5)
    ap.add_argument("--keep-pause", type=float, default=0.25); ap.add_argument("--fillers")
    a = ap.parse_args()
    d = json.load(open(a.transcript, encoding="utf-8")); W = d["words"]
    fill = EN | FA | set((a.fillers or "").split(",")) - {""}
    cuts = []
    for k, w in enumerate(W):
        if w["type"] == "audio_event":
            cuts.append({"start": w["start"], "end": w["end"], "reason": "audio_event", "text": w["text"]})
        elif w["type"] == "word" and norm(w["text"]) in fill:
            cuts.append({"start": max(0, w["start"] - 0.02), "end": w["end"] + 0.04, "reason": "filler", "text": w["text"]})
        if k + 1 < len(W):
            gap = W[k + 1]["start"] - w["end"]
            if gap > a.pause:
                cuts.append({"start": w["end"] + a.keep_pause / 2, "end": W[k + 1]["start"] - a.keep_pause / 2,
                             "reason": "pause %.2fs" % gap, "text": ""})
    # restarted phrases: same 3-word opening appears twice within 12 s -> earlier attempt is a dead take candidate
    words = [norm(w["text"]) for w in W]
    seen = {}
    for k in range(len(W) - 2):
        key = tuple(words[k:k + 3])
        if not all(key): continue
        if key in seen and W[k]["start"] - W[seen[key]]["start"] < 12:
            j = seen[key]
            cuts.append({"start": W[j]["start"], "end": W[k]["start"] - 0.02, "reason": "restart? (earlier take of the same line)",
                         "text": " ".join(w["text"] for w in W[j:k])})
        seen[key] = k
    cuts.sort(key=lambda c: c["start"])
    # merge overlaps
    merged = []
    for c in cuts:
        if merged and c["start"] <= merged[-1]["end"]:
            merged[-1]["end"] = max(merged[-1]["end"], c["end"]); merged[-1]["reason"] += " + " + c["reason"]
        else: merged.append(dict(c))
    keep, t = [], 0.0
    for c in merged:
        if c["start"] - t > 0.05: keep.append([round(t, 3), round(c["start"], 3)])
        t = c["end"]
    if d["duration"] - t > 0.05: keep.append([round(t, 3), round(d["duration"], 3)])
    saved = sum(c["end"] - c["start"] for c in merged)
    out = os.path.join(os.path.dirname(os.path.abspath(a.transcript)), "cuts.json")
    json.dump({"cuts": merged, "keep": keep, "saved_s": round(saved, 2)}, open(out, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    print("%d cuts, saves %.1fs of %.1fs -> %s" % (len(merged), saved, d["duration"], out))

if __name__ == "__main__":
    main()
