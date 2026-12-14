"""Video/audio -> word-level transcript with ElevenLabs Scribe v2 (the studio's only transcriber).

Usage:  python tools/transcribe.py INPUT [--out DIR] [--lang fa|en|...] [--speakers N]
Writes in DIR (default: next to INPUT, folder INPUT_stem.edit/):
  audio.wav          16 kHz mono extract (ffmpeg)
  transcript.json    {words:[{i,text,start,end,type,speaker,conf}], language, duration}
  transcript.md      readable: one line per sentence with [start-end] so a human/LLM can pick hooks & cuts
Key: env ELEVENLABS_API_KEY (never printed). Cost: one Scribe call per file.
"""
import argparse, json, os, re, subprocess, sys

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("input"); ap.add_argument("--out"); ap.add_argument("--lang"); ap.add_argument("--speakers", type=int)
    a = ap.parse_args()
    stem = os.path.splitext(os.path.basename(a.input))[0]
    out = a.out or os.path.join(os.path.dirname(os.path.abspath(a.input)), stem + ".edit")
    os.makedirs(out, exist_ok=True)
    wav = os.path.join(out, "audio.wav")
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", a.input, "-vn", "-ac", "1", "-ar", "16000", wav], check=True)

    from elevenlabs.client import ElevenLabs
    c = ElevenLabs(api_key=os.environ["ELEVENLABS_API_KEY"])
    kw = dict(model_id="scribe_v2", timestamps_granularity="word", tag_audio_events=True, diarize=True)
    if a.lang: kw["language_code"] = a.lang
    if a.speakers: kw["num_speakers"] = a.speakers
    with open(wav, "rb") as f:
        r = c.speech_to_text.convert(file=f, **kw)

    words = []
    for w in r.words or []:
        if w.type == "spacing":
            continue
        words.append({"i": len(words), "text": w.text, "start": round(w.start or 0, 3), "end": round(w.end or 0, 3),
                      "type": w.type, "speaker": getattr(w, "speaker_id", None),
                      "conf": round(float(getattr(w, "logprob", 0) or 0), 3)})
    dur = max([w["end"] for w in words] or [0])
    json.dump({"language": getattr(r, "language_code", None), "duration": dur, "words": words},
              open(os.path.join(out, "transcript.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)

    # sentences for the readable file
    lines, cur = [], []
    def flush():
        if cur:
            txt = " ".join(w["text"].strip() for w in cur).strip()
            lines.append("[%6.2f-%6.2f] #%d-%d %s" % (cur[0]["start"], cur[-1]["end"], cur[0]["i"], cur[-1]["i"], txt))
            cur.clear()
    for k, w in enumerate(words):
        cur.append(w)
        gap = (words[k + 1]["start"] - w["end"]) if k + 1 < len(words) else 9
        if w["type"] == "word" and re.search(r"[.!?؟…]$", w["text"].strip()) or gap > 0.7:
            flush()
    flush()
    open(os.path.join(out, "transcript.md"), "w", encoding="utf-8").write("\n".join(lines) + "\n")
    print("words=%d duration=%.1fs lang=%s -> %s" % (len(words), dur, getattr(r, "language_code", "?"), out))

if __name__ == "__main__":
    main()
