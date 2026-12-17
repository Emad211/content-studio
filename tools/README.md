# Tools

Environment: ffmpeg/ffprobe on PATH. Python: the toolbox venvs from `tools/setup/install.ps1` (Windows) or `install.sh` (macOS/Linux). Below, `venv-light python` means `<toolbox>/venv-light/Scripts/python` (Windows) or `<toolbox>/venv-light/bin/python`; `<toolbox>` is `$STUDIO_TOOLBOX` or `.toolbox/` in this repo.

## Ready
| Tool | What | Example |
|---|---|---|
| `align_words.py` | Word-exact forced alignment of an existing transcript via WhisperX wav2vec2 (`venv-gpu`) | `venv-gpu python tools/align_words.py TAKE.edit/ --lang fa` |
| `bg_replace_rvm.py` | Person matting (RVM, GPU) → replace background with a still or looping video, choke/feather, light-wrap, NVENC | `venv-gpu python tools/bg_replace_rvm.py in.mp4 out.mp4 --bg-video bg.mp4 --lightwrap 0.3 --nvenc` |
| `blender_scene_template.py` | Headless Blender 5.2 scene template (isometric, EEVEE, PNG frames) | see skill `blender-motion` |
| `script_lint_fa.py` | Persian reel script linter: hook length and time, opener, long lines, jargon before the end, proof timing, one ask, total length at your pace | `python3 -I tools/script_lint_fa.py script.md --target 60 --pace 150` |
| `caption_fa.py` | Persian Instagram Reels/feed caption linter (`brand/caption-playbook.md` & `rules/instagram-spec.md`) | `PYTHONUTF8=1 venv-light python tools/caption_fa.py draft.txt --series --keywords "تیم چندایجنتی,Claude Code"` |
| `check_skills.py` | Validate (and `--fix`) every SKILL.md front matter like strict skill loaders do; broken ones are silently dropped | `venv-light python tools/check_skills.py --fix` |
| `compose_stage.py` | Speaker "stage": RVM matte (GPU) + grade + rim light + backdrop + virtual camera moves | `venv-gpu python tools/compose_stage.py cut.mp4 stage.mp4` |
| `contact_sheet.py` | Contact sheet (per second / per beat / timestamps), flags black frames; `--loop-check` compares first vs last frame pixel by pixel | `py -3.12 tools/contact_sheet.py projects/x/out.mp4 --bpm 120` |
| `cut_plan.py` | Transcript → proposed cuts: fillers (EN+FA), long pauses, dead/repeated takes → `cuts.json` (a proposal, reviewed by Claude) | `python tools/cut_plan.py inbox/talk.edit/transcript.json` |
| `edl_words.py` | Map transcript words onto the edited EDL timeline (`words_out.json` + phrase groups) | `venv-light python tools/edl_words.py edl.json transcript.json` |
| `eleven_audio.py` | ElevenLabs music + SFX generation helpers (**paid-gated**: run only when task names a budget) | see docstring |
| `enhance_video.py` | Denoise + upscale low-quality footage (Real-ESRGAN general v3 + optional GFPGAN 1.4, `venv-gpu`) | `venv-gpu python tools/enhance_video.py in.mp4 out.mp4 --dn 0.5` |
| `face_reframe_yunet.py` | Face-tracking 16:9 → 9:16 crop with smoothing (CPU) | `venv-light python tools/face_reframe_yunet.py in.mp4 out.mp4` |
| `ig_export.py` | Instagram Reels delivery master exporter & ffprobe verifier per `rules/instagram-spec.md` | `venv-light python tools/ig_export.py in.mp4 -o out_igmaster.mp4` |
| `ig_preview.py` | Instagram re-encode simulator (1080p + 720p), side-by-side PNGs, per-frame SSIM + edge-energy ratio | `venv-light python tools/ig_preview.py master.mp4 --auto 6` |
| `ig_safe_check.mjs` | Instagram safe-zone gate per `rules/instagram-spec.md` (OFF-FRAME, UI-ZONE, MARGIN; `data-bleed` for bleed layers) | `node tools/ig_safe_check.mjs projects/x/reel` |
| `matte_export.py` | RVM person matte → lossless gray `.mkv` + optional VP9-alpha cutout `.webm` (`venv-gpu`) | `venv-gpu python tools/matte_export.py src.mp4 matte.mkv` |
| `night_relight.py` | Day-for-night talking-head relight via RVM matte (`venv-gpu`, separate room/person grades) | `venv-gpu python tools/night_relight.py in.mp4 out.mp4 --preset front` |
| `pinterest_fetch.py` | Pinterest search page → download HLS videos + images → contact sheets → analysis (see visual-research skill) | `py -3.12 tools/pinterest_fetch.py refs.json --out references/moodboards/x` |
| `ref_analyze.py` | Reference video → numbers: shots, median shot length, cuts/min, palette (hex + share), brightness | `py -3.12 tools/ref_analyze.py refs/*.mp4 --json analysis.json` |
| `render_edl.py` | `edl.json` → ffmpeg: reorder segments (hook first), 16:9→9:16 reframe, punch-in/drift, audio crossfades, loudness per `rules/instagram-spec.md` | `python tools/render_edl.py projects/x/edl.json [--preview]` |
| `sam2_track.py` | SAM 2.1 object/screen tracking → lossless soft mask `.mkv` (`venv-gpu`) | `venv-gpu python tools/sam2_track.py in.mp4 out.mkv --auto-screen` |
| `studio_tmp.py` | Temp folder helper (`make_tmp`/`drop_tmp`) inside `.tmp/` so low-integrity sandboxes can write | `from studio_tmp import make_tmp, drop_tmp` |
| `test_caption_fa.py` | Unit tests for `caption_fa.py` against `brand/caption-playbook.md` | `PYTHONUTF8=1 venv-light python tools/test_caption_fa.py` |
| `test_render_edl.py` | Unit tests for `render_edl.py` | `venv-light python tools/test_render_edl.py` |
| `transcribe.py` | Video/audio → word-level transcript via ElevenLabs Scribe v2 (**paid-gated**: run only when task names a budget) | `venv-light python tools/transcribe.py inbox/talk.mp4 --lang fa` |
| `transcribe_gemini.py` | Gemini video transcriber + visual beats fallback (`transcript.json`, `transcript.md`, `visual.json`) | `venv-light python tools/transcribe_gemini.py in.mp4 --lang fa` |
| `transcribe_local.py` | Free local GPU fallback transcriber (`faster-whisper`; Persian = givia's Persian whisper-turbo v6, fetched and converted on first run, else large-v3) with `transcribe.py` output shape | `venv-gpu python tools/transcribe_local.py in.mp4 --lang fa` |
| `wall_insert.py` | Track & replace empty wall picture frames with occlusion + grain/softness match (`venv-gpu`) | `venv-gpu python tools/wall_insert.py in.mp4 out.mp4 --img top=poster.png` |

## Useful one-liners
```bash
# probe
ffprobe -v quiet -print_format json -show_streams -show_format in.mp4 > probe.json
# frames -> mp4 (virtual-clock renders)
ffmpeg -framerate 30 -i frames/%05d.png -c:v libx264 -pix_fmt yuv420p -crf 16 out.mp4
# Instagram delivery master + loudness (use rules/instagram-spec.md & tools/ig_export.py)
venv-light python tools/ig_export.py in.mp4 -o out_igmaster.mp4
# transparent ProRes 4444 overlay
ffmpeg -framerate 30 -i ov/%05d.png -c:v prores_ks -profile:v 4444 -pix_fmt yuva444p10le overlay.mov
ffmpeg -i base.mp4 -i overlay.mov -filter_complex "[0][1]overlay=0:0" -c:a copy out.mp4
# silence map (first pass; refine with rules/editing-params.md)
ffmpeg -i in.mp4 -af silencedetect=noise=-35dB:d=0.05 -f null -
```

## To build (roadmap)
- [ ] `render_html.py` — capture `scene.html` frames headless with a virtual clock (Playwright)
- [ ] `pacing_check.py` — compare shot lengths vs storyboard and beat grid
