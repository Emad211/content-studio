"""Generate music + SFX with ElevenLabs. Key comes from env ELEVENLABS_API_KEY (never printed).
Usage: python tools/eleven_audio.py OUT_DIR   (edit JOBS below or import and call gen_music/gen_sfx)"""
import os, sys
from elevenlabs.client import ElevenLabs

c = ElevenLabs(api_key=os.environ["ELEVENLABS_API_KEY"])

def save(stream, path):
    with open(path, "wb") as f:
        for chunk in stream:
            f.write(chunk)
    print("saved", path, os.path.getsize(path))

def gen_music(prompt, ms, path):
    save(c.music.compose(prompt=prompt, music_length_ms=ms, model_id="music_v2_5"), path)

def gen_sfx(text, seconds, path, influence=0.5):
    save(c.text_to_sound_effects.convert(text=text, duration_seconds=seconds, prompt_influence=influence), path)

if __name__ == "__main__":
    out = sys.argv[1]; os.makedirs(out, exist_ok=True)
    gen_music("Minimal modern electronic, soft sub pulse and clean muted percussion at 110 bpm, "
              "airy and precise, slowly building, instrumental, no vocals, ends on a clean button, "
              "technology product film", 18000, os.path.join(out, "music.mp3"))
    gen_sfx("soft muted thud of a small block landing on a metal plate, short, clean, no reverb", 0.8, os.path.join(out, "drop.mp3"))
    gen_sfx("short clean electronic tick, subtle UI click", 0.5, os.path.join(out, "tick.mp3"))
    gen_sfx("heavy soft mechanical press stamp, deep thunk, short", 1.0, os.path.join(out, "press.mp3"))
    gen_sfx("short rising riser then clean soft impact, minimal, cinematic, 2 seconds", 2.2, os.path.join(out, "riser.mp3"))
