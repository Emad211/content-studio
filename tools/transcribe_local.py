"""Local fallback transcriber (faster-whisper, GPU) with the same output as transcribe.py.

Usage: venv-gpu python tools/transcribe_local.py IN1.mp4 [IN2.mp4 ...] [--lang fa] [--model large-v3]
Writes INPUT_stem.edit/{audio.wav, transcript.json, transcript.md}. Use when ElevenLabs is unavailable.
"""
import argparse, json, os, subprocess
TOOLBOX = os.environ.get("STUDIO_TOOLBOX") or os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), ".toolbox")
os.environ.setdefault("HF_HOME", os.path.join(TOOLBOX, "hf-cache"))

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("inputs", nargs="+"); ap.add_argument("--lang", default="fa"); ap.add_argument("--model", default="large-v3")
    a = ap.parse_args()
    from faster_whisper import WhisperModel
    m = WhisperModel(a.model, device="cuda", compute_type="int8_float16")
    for inp in a.inputs:
        stem = os.path.splitext(os.path.basename(inp))[0]
        out = os.path.join(os.path.dirname(os.path.abspath(inp)), stem + ".edit"); os.makedirs(out, exist_ok=True)
        wav = os.path.join(out, "audio.wav")
        subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", inp, "-vn", "-ac", "1", "-ar", "16000", wav], check=True)
        segs, _ = m.transcribe(wav, language=a.lang, word_timestamps=True, vad_filter=False, beam_size=5,
                               condition_on_previous_text=False)
        words, lines = [], []
        for s in segs:
            lines.append(f"[{s.start:.2f}-{s.end:.2f}] {s.text.strip()}")
            for w in s.words or []:
                words.append({"i": len(words), "text": w.word.strip(), "start": round(w.start, 3), "end": round(w.end, 3),
                              "type": "word", "speaker": "s0", "conf": round(w.probability, 3)})
        dur = max([w["end"] for w in words] or [0])
        json.dump({"language": a.lang, "duration": dur, "words": words},
                  open(os.path.join(out, "transcript.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
        open(os.path.join(out, "transcript.md"), "w", encoding="utf-8").write("\n".join(lines) + "\n")
        print("==", stem); print("\n".join(lines))

if __name__ == "__main__":
    main()
