# vibe-intro (creator edit, 2026-10-27)
- 44.1 s, 1080x1920, 30 fps, -14 LUFS. Source: 49.9 s talking head (Persian), 720x1280.
- Layout: top half motion graphics (HyperFrames), bottom half speaker "stage"; Persian word-timed captions at the seam (Vazirmatn Bold).
- Pipeline: `tools/transcribe.py` (Scribe v2, fa) -> `cut_plan.py` -> manual EDL (`src/edl.json`: hook "شما بلاک هستین" moved to frame 0, pauses/false start/laughs cut) -> `render_edl.py` -> `compose_stage.py` (RVM matte on GPU 0.87x realtime, grade, accent rim light, ink grid backdrop, 20 camera keys: push-ins, roll, parallax) -> `edl_words.py` (caption times) -> HyperFrames (`src/build_index.py` + `src/page.template.html`) -> loudnorm.
- Graphics beats timed to words: 403 card (hook), vibe-coding prompt, lock "nerds only" -> opens, path/growth, 3 blocked slots (RTL order), BLOCKED slam with shake, name tag, setup pipeline.
- Sound: ElevenLabs music_v2_5 (45 s, -> 0.20 volume) + drop/tick/riser/press SFX on visible events.
- Fixes along the way: laptop edge matted (fade below y=850), orange skin (WB 0.945/1/1.07), slab at bottom (AO from un-faded alpha).
