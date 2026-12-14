---
name: creator-edit
description: "End-to-end editing of the creator's OWN videos (a programmer making Instagram Reels, YouTube tutorials and Shorts): talking head, talking head + screen recording, screen recording + voiceover, and motion graphics with the creator's voice. Transcribes with ElevenLabs, cuts fillers/pauses/dead takes, builds hooks from the transcript, reframes to 9:16, replaces the background naturally, composes face + screen layouts, adds motion graphics and captions, masters audio. Use whenever the user uploads/records a video of themselves or a screen recording and wants it edited (\"ادیت کن\", \"هوک بساز\", \"بک‌گراند رو عوض کن\")."
---

# Creator edit — the four formats

Entry order: `social-hooks` (hook/structure) · rules: `rules/social-rules.md`, `rules/editing-craft.md`, `rules/editing-params.md`, `rules/ban-list.md` §7–9.
Interpreter: `$STUDIO_TOOLBOX\venv-light\Scripts\python.exe` (CPU tools) · `venv-gpu` (matting). Footage lives in `inbox/`, work in `projects/<slug>/`.
Imported deeper skills: `short-form-edit` (curiosity-led openings, story cuts, verified HyperFrames render), `cut-silences`, `cut-mistakes`, `video-storytelling`, `hyperframes-video-beats` (motion-graphic beats over long talking-head), `short-editing` (paper-style short engine), `steal` (copy a creator's style). Use them for their specialty; this skill is the router + glue.

## 0. Intake (ONE message)
Format (A–D below), platform + length, language (Persian/English), topic + the one idea, brand, footage files, whether background change / motion graphics / captions / music are wanted, a reference creator.

## 1. Always first: transcript → data
```
venv-light python tools/transcribe.py inbox/take.mp4 --lang fa      # -> inbox/take.edit/transcript.json + transcript.md
venv-light python tools/cut_plan.py inbox/take.edit/transcript.json # fillers, pauses, dead takes -> cuts.json (a PROPOSAL)
py -3.12 tools/contact_sheet.py inbox/take.mp4 --every 2            # to SEE the footage
```
Read `transcript.md` + `cuts.json` yourself. Decide: keep the last good take of repeated lines; keep deliberate repeats/pauses; fix mis-heard words in captions later from the script. Screen recordings: transcribe the voiceover the same way; add `ffmpeg -vf` scene-change/frame diff to find when the UI changes.

## 2. Plan on paper, show the user
`paper-edit.md`: hook candidates (social-hooks), order of beats, where screen/graphics/b-roll cut in, re-hooks, ending. Approval, then build `edl.json`.

## 3. Build `edl.json` → render (`tools/render_edl.py`, schema in its docstring)
Hook segment first, then the rest; alternate crop levels 1.0 / 1.15–1.2; `drift` 0.02–0.03 between cuts. `--preview` for quick checks, final with `--nvenc`.

## Formats
**A. Talking head only** — transcript cuts → hook-first EDL → 16:9→9:16 (`tools/face_reframe_yunet.py` follows the face with a smoothed crop; or fixed `focus` in the EDL if the creator sits still) → captions (HyperFrames/`captions-overlay`, 1–4 words, safe box) → audio chain (editing-craft §5; Voice Isolator if noisy) → −14 LUFS.

**B. Talking head + screen recording** — two sources: face track and screen track, sync by the claps/first word or by transcript. Layout per beat (social-rules 14–16): talk beats = face full-screen; code beats = full-screen code with face bubble, or split (face 35 % / screen 65 % on 9:16). **Zoom into the code** (punch-in on the relevant lines with a 0.3–0.5 s eased zoom, cursor highlight) instead of shrinking the font; speed ramps on boring parts (1.5–4×, never under narration). Compose with HyperFrames (face video + screen video as clips with `clip-path`/wrappers) or ffmpeg `overlay`; keep audio from the face mic.

**C. Screen recording + voiceover** — transcript gives the beats; cut dead time, speed up loading, zoom to the active line, add callouts (HyperFrames cards, arrows ≤ 2 s), show the output after the code. ElevenLabs TTS can re-record a flubbed line only if the creator approves a cloned voice — otherwise re-record.

**D. Motion graphics + creator's voice** — the voice is the clock. Transcript word times anchor each graphic (animation END lands on the stressed word, ≤1 frame early). Build the graphics with `motion-graphics` (HyperFrames; `hyperframes-video-beats`, `system-diagram-animation`, `kinetic-typography`, `data-story-charts`), render, put the voice under it. Facecam inside the graphic: matte the person (below) and place them in the world.

## Natural background replacement (tested 2026-10-27, RTX 4060)
```
venv-gpu python tools/bg_replace_rvm.py in.mp4 out.mp4 --bg-video motion.mp4 --choke 1 --feather 1 --lightwrap 0.3 --nvenc
```
- Robust Video Matting (GPL-3.0 weights; fine for our own content, keep in mind for client resale). 0.87× realtime at 720p; 1 min of 1080p ≈ 2–3 min. Hair edges soft, no halo on the test clip.
- Natural look checklist: **match the light** (background brightness/colour direction ≈ the key light on the face; warm face + cold bg looks pasted), `--lightwrap 0.2–0.4`, `--choke 1 --feather 1`, keep the original audio, **add a subtle shared grain/blur** to both layers, don't put bright text where the person's head/hands cross; design backgrounds with empty space on the speaker's side; blurred/darkened bg reads more real than a busy one.
- Check frames at fast hand movement and hair blowing (contact sheet at 0.25 s) before delivering. Poor source (bad light, hair vs similar-colour bg, motion blur) = say so.
- Not tested yet: MatAnyone / SAM for harder cases; long clips (one 8 s test).

## Captions

Before any render goes to the owner, run `rules/edit-qa.md` (lip sync, cut strips, captions never over the mouth, pops scan). Sound: `rules/sound-design.md`.
Word-timed from `transcript.json` (karaoke/word-pop) via `captions-overlay`; Persian needs RTL + a proper Persian font (Vazirmatn) registered with `@font-face` in `assets/fonts/`; proofread every name/number against the script.

## Deliver + learn
Three viewings (full / muted / audio-only), `rules/qa-checklist.md` editing section, loudness measured, safe box checked. Then `self-improve` (log hook type used, user verdict, what retention data later says).

## Persian (RTL) layout rules
- The first item the speaker mentions goes on the **RIGHT**, the next to its left (three cards: payment → right, account → middle, free plan → left). Pipelines/arrows flow right → left.
- Captions: `direction: rtl`, font **Vazirmatn Bold** loaded with `@font-face` from `assets/fonts/`; the active word is highlighted, 1–4 words per card.
- Never leave the graphics half empty for more than ~1.5 s: use placeholder shapes that fill in on the spoken word.
- Latin UI text (prompts, error codes) stays LTR inside its own element (`direction: ltr`).
