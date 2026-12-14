"""Word-exact timing: force-align an existing transcript (e.g. Gemini's text) to the audio with WhisperX wav2vec2.

Usage (venv-gpu): python tools/align_words.py TAKE.edit/ [TAKE2.edit/ ...] [--lang fa] [--device cpu|cuda]
Reads TAKE.edit/transcript.json (+ audio.wav or the sibling TAKE.mp4), writes TAKE.edit/words_aligned.json:
  {"words":[{"text","start","end","score"}], "source":"whisperx-align"}
Sentence windows come from the existing transcript; text is kept exactly, only times are refined.
"""
import argparse, json, os, subprocess
TOOLBOX = os.environ.get("STUDIO_TOOLBOX") or os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), ".toolbox")
os.environ.setdefault("HF_HOME", os.path.join(TOOLBOX, "hf-cache"))


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("dirs", nargs="+"); ap.add_argument("--lang", default="fa"); ap.add_argument("--device", default="cuda")
    a = ap.parse_args()
    import whisperx
    model, meta = whisperx.load_align_model(language_code=a.lang, device=a.device)
    for d in a.dirs:
        d = d.rstrip("/\\")
        tj = json.load(open(os.path.join(d, "transcript.json"), encoding="utf-8"))
        wav = os.path.join(d, "audio.wav")
        if not os.path.exists(wav):
            src = d[:-5] + ".mp4"
            subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", src, "-vn", "-ac", "1", "-ar", "16000", wav], check=True)
        audio = whisperx.load_audio(wav)
        words = [w for w in tj["words"] if w.get("type", "word") == "word"]
        # group into segments: break on gaps > 0.35 s (sentence windows), pad 0.15 s
        segs, cur = [], []
        for w in words:
            if cur and w["start"] - cur[-1]["end"] > 0.35:
                segs.append(cur); cur = []
            cur.append(w)
        if cur: segs.append(cur)
        segments = [{"start": max(0, s[0]["start"] - 0.15), "end": s[-1]["end"] + 0.15,
                     "text": " ".join(w["text"] for w in s)} for s in segs]
        r = whisperx.align(segments, model, meta, audio, a.device, return_char_alignments=False)
        out = []
        for s in r["segments"]:
            for w in s.get("words", []):
                out.append({"text": w["word"], "start": round(w.get("start", -1), 3) if "start" in w else None,
                            "end": round(w.get("end", -1), 3) if "end" in w else None, "score": round(w.get("score", 0), 2)})
        json.dump({"words": out, "source": "whisperx-align"}, open(os.path.join(d, "words_aligned.json"), "w", encoding="utf-8"),
                  ensure_ascii=False, indent=1)
        miss = sum(1 for w in out if w["start"] is None)
        print(f"{os.path.basename(d)}: {len(out)} words, unaligned {miss}: " +
              " ".join(f"{w['text']}[{w['start']}]" for w in out))


if __name__ == "__main__":
    main()
