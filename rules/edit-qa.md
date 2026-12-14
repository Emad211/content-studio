# Edit QA checks (face footage + captions + render)

Imported 2026-12-01 from herk-edit-kit `docs/EDITING-PLAYBOOK.md` and howseen-ai/claude-motion-design (both MIT),
adapted to our split format (2D motion top, the speaker's face bottom). Run these before showing any render to the owner.
Complements `rules/qa-checklist.md` and `rules/instagram-spec.md`.

## Cuts and lip sync
- **Lip sync:** match cut frames against the raw takes. Equal frame counts do not prove the right frames were picked.
- **Frame strips across every cut:** 10 frames each side (`ffmpeg -ss <t-0.33> -i out.mp4 -vf "scale=180:-1,tile=20x1" -frames:v 1 strip.png`). Catches one-frame empty panels and captions flashing over the wrong shot.
- **Every word whole:** transcribe the final render and compare words at every cut with the raw take. A clipped word can still be transcribed right; cut only after a word fully decays (transcripts end words 40-80 ms before the sound does).
- Cut between phrases, never inside one. Cutting a filler out of a phrase makes the neighbouring words sound clipped; fewer cuts that run a little longer sound better.
- Pacing reference (English reels, re-measure on Persian): speech starts within 0.1 s; dead air between phrases < 0.2 s; natural beats after a comma 0.2-0.4 s stay.

## Captions
- **Never over the mouth or chin,** least of all in the first 2.5 s. Read the first 2.5 s frame by frame and the first frame after every face cut.
- In the split layout captions sit on the seam / above the head (current ep03 layout: `#captions top: 1026px`), inside the IG safe zone.
- **Contrast:** measure the pixels behind every caption; never white on light. One caption look for the whole reel.
- Captions ≥ 0.7 s on screen, ≤ 17 characters/s, no 1-3 frame gaps, a word lights on its start frame and never before. Drop words whisper hallucinated over trailing silence.
- Persian + English: never glue a Persian suffix to a Latin word ("worktreeـه" renders reversed). Write the Latin word alone.

## Render checks
- **Pops scan:** flag a frame n that differs from both neighbours while n−1 ≈ n+1 (one-frame flash).
- **Loop seam** (looping reels only): compare seek(0) with seek(T), T−1f, T−1.75f; `ffmpeg -stream_loop 1 -i final.mp4 -c copy loop_check.mp4` and watch the seam.
- **Draft first:** 960×540, crf 23 veryfast, to judge rhythm before the full-quality master.
- **Media in HyperFrames needs an `id`**, or the renderer freezes that video (lint error `media_missing_id`).
- Frame 0 must carry the hook text (Explore autoplay and the cover use it).

## Critique loop (2-4 rounds)
Capture a frame at every beat and 0.3 s after, make a contact sheet, score each shot 1-10 on: hook in the first 2 s, readability at 360 px, motion quality, variety (something new every 2-4 s), composition, accuracy, sound sync. Fix only shots ≤ 7 and leave the rest alone. The judge is a different model from the builder. AI "watch tests" are noisy: verify every complaint on real frames before acting.
