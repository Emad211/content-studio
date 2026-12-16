"""Local fallback transcriber (faster-whisper, GPU) with the same output as transcribe.py.

Usage: venv-gpu python tools/transcribe_local.py IN1.mp4 [IN2.mp4 ...] [--lang fa] [--model PATH_OR_NAME]
Writes INPUT_stem.edit/{audio.wav, transcript.json, transcript.md}. Use when ElevenLabs is unavailable.

Persian (--lang fa, the default) uses givia/whisper-large-v3-turbo-persian v6 (CC-BY-4.0, by givia): WER 12.6 vs
27.8 for openai/whisper-large-v3 on its model card, colloquial spelling, punctuation, and about 3x faster.
First run downloads it from Hugging Face at a pinned commit (~3.2 GB) and converts it once to CTranslate2 fp16 in
<toolbox>/models/whisper-turbo-fa-v6-ct2 (~1.5 GB). Other languages use large-v3.
"""
import argparse, json, os, subprocess, wave
TOOLBOX = os.environ.get("STUDIO_TOOLBOX") or os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), ".toolbox")
os.environ.setdefault("HF_HOME", os.path.join(TOOLBOX, "hf-cache"))
FA_REPO, FA_REV = "givia/whisper-large-v3-turbo-persian", "e817c3218df7ef652590f3e53b9035ab8f2c5fb2"  # v6, 2026-12-13
FA_MODEL = os.path.join(TOOLBOX, "models", "whisper-turbo-fa-v6-ct2")
FA_FILES = ["config.json", "generation_config.json", "model.safetensors", "preprocessor_config.json", "tokenizer.json",
            "tokenizer_config.json", "special_tokens_map.json", "added_tokens.json", "vocab.json", "merges.txt", "normalizer.json"]

def ensure_fa_model():
    """Download the pinned Persian model once and convert it for faster-whisper."""
    if os.path.exists(os.path.join(FA_MODEL, "model.bin")):
        return FA_MODEL
    from huggingface_hub import hf_hub_download
    from ctranslate2.converters import TransformersConverter
    src = FA_MODEL + "-src"
    print(f"First run: downloading {FA_REPO} (~3.2 GB) and converting it to {FA_MODEL} ...", flush=True)
    for f in FA_FILES:
        hf_hub_download(FA_REPO, f, revision=FA_REV, local_dir=src)
    # Its tokenizer_config.json was written by transformers 5 (extra_special_tokens as a list), which 4.x cannot read.
    p = os.path.join(src, "tokenizer_config.json")
    c = json.load(open(p, encoding="utf-8"))
    if isinstance(c.get("extra_special_tokens"), list):
        c.pop("extra_special_tokens")
        json.dump(c, open(p, "w", encoding="utf-8"), ensure_ascii=False)
    TransformersConverter(src, copy_files=["tokenizer.json", "preprocessor_config.json"]).convert(FA_MODEL, quantization="float16")
    print("Converted. You may delete", src, "to free ~3.2 GB.", flush=True)
    return FA_MODEL

def load_wav(path):
    import numpy as np  # read the 16 kHz mono wav ourselves; some PyAV versions break faster-whisper's decode_audio
    with wave.open(path) as w:
        return np.frombuffer(w.readframes(w.getnframes()), np.int16).astype(np.float32) / 32768

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("inputs", nargs="+"); ap.add_argument("--lang", default="fa"); ap.add_argument("--model")
    a = ap.parse_args()
    a.model = a.model or (ensure_fa_model() if a.lang == "fa" else "large-v3")
    try:
        import torch  # noqa: F401  on Windows this puts torch/lib (cublas64_12, cudnn64_9) on the DLL path for CTranslate2
    except ImportError:
        pass
    from faster_whisper import WhisperModel
    m = WhisperModel(a.model, device="cuda", compute_type="int8_float16")
    for inp in a.inputs:
        stem = os.path.splitext(os.path.basename(inp))[0]
        out = os.path.join(os.path.dirname(os.path.abspath(inp)), stem + ".edit"); os.makedirs(out, exist_ok=True)
        wav = os.path.join(out, "audio.wav")
        subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", inp, "-vn", "-ac", "1", "-ar", "16000", wav], check=True)
        segs, _ = m.transcribe(load_wav(wav), language=a.lang, word_timestamps=True, vad_filter=False, beam_size=5,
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
