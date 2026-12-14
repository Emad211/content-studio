"""Gemini transcriber (video in -> words + visual beats). Fallback when ElevenLabs is unavailable.

Usage: venv-light python tools/transcribe_gemini.py IN1.mp4 [IN2.mp4 ...] [--lang fa] [--model gemini-4-argon]
Key: GEMINI_API_KEY from env or ContentStudio/.env (git-ignored, never printed).
Writes INPUT_stem.edit/{transcript.json, transcript.md, visual.json}; same transcript.json shape as transcribe.py.
Word times from an LLM are approximate (~0.1-0.3 s): snap cuts to the audio waveform before final render.
"""
import argparse, json, os, sys
from concurrent.futures import ThreadPoolExecutor

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

PROMPT = """You are a professional subtitle editor and film editor. The clip is one take of {context}.
Return JSON only.
1. "words": every spoken word VERBATIM in {lang} script (keep colloquial spelling, fillers like «اِ», «خب», repeats and
   false starts; do NOT clean up), each with start and end in seconds (3 decimals) measured from the start of the file.
   Non-speech sounds (sigh, laugh, slurp, keyboard, groan) as items with type "event" and text in English in brackets.
2. "sentences": the same speech grouped into sentences/phrases with start, end, text.
3. "beats": visual description of the action every time it changes: start, end, what the person does, facial
   emotion, camera framing (close/medium/wide, angle), anything on screen (monitor text etc.), and quality problems
   (blur, shake, out of focus, bad exposure).
4. "best_moment": start/end of the strongest usable performance moment and why.
5. "issues": list of problems (flubbed words, retakes inside the clip, dead air at start/end with times).
Be precise with timestamps; listen to the waveform onsets."""

SCHEMA = {
    "type": "object",
    "properties": {
        "words": {"type": "array", "items": {"type": "object", "properties": {
            "text": {"type": "string"}, "start": {"type": "number"}, "end": {"type": "number"},
            "type": {"type": "string", "enum": ["word", "event"]}}, "required": ["text", "start", "end", "type"]}},
        "sentences": {"type": "array", "items": {"type": "object", "properties": {
            "start": {"type": "number"}, "end": {"type": "number"}, "text": {"type": "string"}},
            "required": ["start", "end", "text"]}},
        "beats": {"type": "array", "items": {"type": "object", "properties": {
            "start": {"type": "number"}, "end": {"type": "number"}, "action": {"type": "string"},
            "emotion": {"type": "string"}, "framing": {"type": "string"}, "on_screen": {"type": "string"},
            "quality": {"type": "string"}}, "required": ["start", "end", "action"]}},
        "best_moment": {"type": "object", "properties": {
            "start": {"type": "number"}, "end": {"type": "number"}, "why": {"type": "string"}}},
        "issues": {"type": "array", "items": {"type": "string"}},
    },
    "required": ["words", "sentences", "beats"],
}


def load_key():
    if os.environ.get("GEMINI_API_KEY"):
        return os.environ["GEMINI_API_KEY"]
    p = os.path.join(ROOT, ".env")
    if os.path.exists(p):
        for line in open(p, encoding="utf-8"):
            k, _, v = line.strip().partition("=")
            if k == "GEMINI_API_KEY":
                return v
    sys.exit("GEMINI_API_KEY not found (env or ContentStudio/.env)")


def run(client, model, path, lang, context):
    from google.genai import types
    stem = os.path.splitext(os.path.basename(path))[0]
    out = os.path.join(os.path.dirname(os.path.abspath(path)), stem + ".edit")
    os.makedirs(out, exist_ok=True)
    data = open(path, "rb").read()
    r = client.models.generate_content(
        model=model,
        contents=[types.Part.from_bytes(data=data, mime_type="video/mp4"), PROMPT.format(lang=lang, context=context)],
        config=types.GenerateContentConfig(response_mime_type="application/json", response_schema=SCHEMA,
                                           temperature=0.1),
    )
    d = json.loads(r.text)
    words = [{"i": i, "text": w["text"], "start": round(w["start"], 3), "end": round(w["end"], 3),
              "type": w.get("type", "word"), "speaker": "s0", "conf": None} for i, w in enumerate(d["words"])]
    json.dump({"language": lang, "duration": max([w["end"] for w in words] or [0]), "words": words, "source": model},
              open(os.path.join(out, "transcript.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    md = [f"[{s['start']:.2f}-{s['end']:.2f}] {s['text']}" for s in d["sentences"]]
    open(os.path.join(out, "transcript.md"), "w", encoding="utf-8").write("\n".join(md) + "\n")
    vis = {k: d.get(k) for k in ("beats", "best_moment", "issues")}
    json.dump(vis, open(os.path.join(out, "visual.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    return stem, md, vis


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("inputs", nargs="+"); ap.add_argument("--lang", default="fa")
    ap.add_argument("--context", default="a short Persian social-media video")
    ap.add_argument("--model", default="gemini-4-hydrogen"); ap.add_argument("--jobs", type=int, default=6)
    a = ap.parse_args()
    from google import genai
    client = genai.Client(api_key=load_key())
    with ThreadPoolExecutor(a.jobs) as ex:
        futs = {p: ex.submit(run, client, a.model, p, a.lang, a.context) for p in a.inputs}
        for p, f in futs.items():
            try:
                stem, md, vis = f.result()
                print(f"== {stem}"); print("\n".join(md))
                for b in vis.get("beats") or []:
                    print(f"  ~ [{b['start']:.1f}-{b['end']:.1f}] {b['action']} | {b.get('emotion','')} | "
                          f"{b.get('framing','')} | {b.get('quality','')}")
                if vis.get("best_moment"):
                    bm = vis["best_moment"]; print(f"  * best {bm.get('start')}-{bm.get('end')}: {bm.get('why')}")
                for i in vis.get("issues") or []:
                    print(f"  ! {i}")
            except Exception as e:
                print(f"== {os.path.basename(p)} FAILED: {type(e).__name__}: {str(e)[:300]}")


if __name__ == "__main__":
    main()
