# «ساعت ۳ صبح» — first reel of @Emad_Builds_Systems (approved v3, 2026-11-13)

Comedy sketch, 5 stages of grief over a bug that is one typo (`max_lenght`). 41.2 s, 1080x1920@30, -13.9 LUFS.
Source: 13 phone takes, 720p, shot in daylight, clipped audio. Project: `projects/3am/` (STATE.md has every decision).

## Pipeline (all scripted, re-runnable)
1. Transcribe: `tools/transcribe_gemini.py` (video in -> words + visual beats) -> `tools/align_words.py` (WhisperX fa forced alignment).
2. Plates per take (`projects/3am/build_plates.py`, `regrade_v3.sh`):
   `tools/enhance_video.py --dn 0.5` (Real-ESRGAN general x4v3+wdn) -> `tools/wall_insert.py` (posters into empty frames, tracked)
   -> `tools/sam2_track.py --auto-screen` (monitor) -> `tools/night_relight.py` (day-for-night: RVM person + chair rule + SAM2 extras).
   Screen close-ups: vidstab tripod lock per segment, then a screen grade (edge falloff), NOT the room relight.
3. Edit: `edit/make_edl.py` (cut list; audio cuts only in real silences) -> `make_audio.py` (adeclip chain) -> `make_sfx.py`
   (4 synthesized SFX on visual events, -14 LUFS) -> `make_picture.py` (punch-ins, real 0.5x slow-mo from 60 fps, holds, matte edit).
4. Graphics: `edit/make_hf.py` -> HyperFrames (`hf/`): stage words behind the head (cutout layer), HUD clock (rolling digits) +
   Kübler-Ross curve, streamed captions (word-timed, terminal cursor, face-safe placement), typo circle + `ht ⇄ th`, pass/fail pills.
5. Render `hyperframes render --crf 14` -> `edit/deliver.sh` (H.264 High CRF 18, 20 Mb/s cap, AAC 256k, faststart).

## Design numbers
ink #EDE6D8, dim #8C98A4, accent red #E5534B until the fix, then green #57C47A. Vazirmatn 700/800 + JetBrains Mono 700.
Captions 70 px, hand-made phrase groups. Stage words 210-330 px (accept 220, fully above the head). Depression: no title (numb).

## What the user corrected (and the rule it became)
shoulder halo/chair flicker -> chair-as-foreground; blurred hand -> SAM2 extra-fg; cut before reaching for the camera / looking back;
clipped «حرف» -> check waveform at every cut; red circle anchor measured on the zoomed frame; «پذیرش» never occluded.
