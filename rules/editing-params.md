# Editing parameters (locked defaults)

Sources: Claude-Editor (lanayepifanova) and chrislema/videoeditor, as reported in the research.
Tune per footage only with a reason, and write the reason in the project's STATE.md.

## Silence removal (Claude-Editor formula)
| Parameter | Value |
|---|---|
| Speech threshold | -35 dB RMS |
| Hysteresis floor (keep trailing consonants) | -37 dB |
| Pad before word (in) | 0.02 s |
| Pad after word (out) | 0.04 s (≈ 2 frames after the word ends) |
| Minimum gap to cut | 0.05 s |
| Envelope resolution | 20 ms |

Then (chrislema): shorten silences > 0.5 s to 0.3 s natural pauses.

## Rhetorical pacing (chrislema)
Transcript split into 3–6 s chunks, each classified:

| Level | Share of runtime | Speed / energy | Vertical 9:16 crop |
|---|---|---|---|
| normal (intro, transitions) | ~60 % | 1.0× | full frame (100 % height) |
| emphasis (key points, rhetorical questions) | ~30 % | 1.25× | 92 % height, centred on face |
| critical (thesis, emotional peaks) | ~10 % | 1.6× | 85 % height, close on face, never cut top of head |

Face position: OpenCV Haar cascade on 10 sampled frames → median box → crop centre.

## Audio mastering
- Loudness & true peak: follow `rules/instagram-spec.md` (two-pass `loudnorm` for finals)
- Presence boost around 3 kHz, warmth around 200 Hz, high-pass ~80 Hz
- Music ducked under speech (sidechain or volume automation)

## Look
- Your own content: follow `brand/<your-brand>/BRAND.md` (palette, type, video look) and `rules/instagram-spec.md`.
- English-language clients only (fallback when no brand file exists): Colour grade "Warm-Punch" (define exact LUT/curves in `brand/` per brand); burned-in captions default font: Big Shoulders Display Bold.

## Overlays
- Motion graphics rendered as transparent ProRes 4444, overlaid with ffmpeg `overlay`
- Positions live in `edl.json`, never hard-coded in the render script

## Token economy (why this structure)
| Operation | Conversational way | Data way |
|---|---|---|
| Resume session | ~300k tokens of history | ~6k (STATE.md) |
| Move a card | ~15k (rewrite 380-line file) | ~500 (1-line JSON patch) |
| Check placement | ~2k (screenshot) | ~50 (read 1 line) |
