---
name: video-editing
description: ENTRY POINT for editing real footage (talking-head, vlogs, interviews, podcasts, Reels/Shorts/TikTok, YouTube) — cutting, story, pacing, J/L cuts, B-roll, sound, colour, captions, delivery — as an editable edit decision list. Routes to short-editing, steal, clips, broll, captions-overlay and the ElevenLabs audio skills. Use whenever the user asks to cut, trim, edit, caption, reframe, master, repurpose, or "edit this like <reference>". Not for designed animation (that is motion-graphics).
---

# Video editing — entry point (separate from motion graphics)

Read first: `rules/editing-craft.md` (how pros cut), `rules/editing-params.md` (numbers),
`rules/ban-list.md` §7–9. Motion graphics for an edit (titles, lower-thirds, boards) are made by the
`motion-graphics` skill and composited here as overlays (transparent ProRes 4444).

## Route
| Job | Skill |
|---|---|
| **The creator's own videos (talking head, + screen recording, voiceover, motion graphics + voice): transcript → hook → cuts → reframe → background → graphics → captions** | `creator-edit` (+ `social-hooks`) |
| Talking-head take → finished vertical short (captions, cuts, boards, music, −14 LUFS) | `short-editing` |
| "Edit like this reel / creator" | `steal` (measures the style), then `short-editing` |
| Long video / podcast → several shorts | `clips` |
| Use the creator's own B-roll | `broll` |
| Captions doctrine over a film | `captions-overlay` |
| Everything else (YouTube long-form, interview, doc-style, client edits) | the workflow below |

## Audio is ElevenLabs (always)
Key in env `ELEVENLABS_API_KEY` (`elevenlabs-setup-api-key` to check; never print it).
- Transcribe with word timestamps: `elevenlabs-speech-to-text` (Scribe v2). Exact script known → Forced Alignment.
- Noisy dialogue: `elevenlabs-voice-isolator` before anything else.
- Voiceover: `elevenlabs-text-to-speech` (model `eleven_v4`; audio tags for delivery; IPA in /slashes/ for names).
- SFX: `elevenlabs-sound-effects` (short, subtle, synced). Music bed: `elevenlabs-music`
  (`music_v2_5`, composition plan with sections timed to the edit's beats).
- Other languages: `elevenlabs-dubbing`. Re-voice a take: `elevenlabs-voice-changer`.
Local fallback only when offline: faster-whisper in `$STUDIO_TOOLBOX\venv-light`.

## Workflow (general edits)
0. **Intake in ONE message**: footage in `inbox/`, platform + aspect, target length, story goal,
   captions (burn/SRT), brand, music mood, reference to match, deliverables.
1. **Analyse once → data** in `projects/<slug>/`: `probe.json` (ffprobe), `transcript.json` (Scribe v2 words),
   `silences.json`, `filmstrip.png` (`py -3.12 tools/contact_sheet.py src --every 2`), scene cuts
   (`tools/ref_analyze.py`), music beats (librosa / beat_this in `$STUDIO_TOOLBOX\venv-gpu`).
2. **Paper edit**: choose and order transcript lines in `paper-edit.md` (hook, shape, re-hooks, close)
   → show the user before cutting picture.
3. **`edl.json`** — segments (in/out, level, crop, speed), J/L offsets, B-roll inserts, overlays, captions,
   music cues, SFX cues, grade. Every change = a patch to this file. Render with ffmpeg from it.
4. **Sound pass** (chain in editing-craft §5), **colour pass** (correct → match → grade).
5. **QA**: three viewings (full, muted, audio-only) + `rules/qa-checklist.md` editing section + contact sheet.
6. Deliver per platform table; hand-off timeline via OpenTimelineIO if a human editor will finish it.
7. `projects/<slug>/STATE.md` updated; approved work → `samples/` with `recipe.md`; then run `self-improve`.

## Tools on this machine ($STUDIO_TOOLBOX)
venv-light: faster-whisper, auto-editor, scenedetect, librosa, ffmpeg-normalize, opencv, mediapipe,
rapidocr, opentimelineio, rembg, elevenlabs SDK. venv-gpu: whisperx, demucs (stems), beat_this.
video2x (upscale / RIFE interpolation). Studio tools: `tools/`.
