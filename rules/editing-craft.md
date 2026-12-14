# Editing craft — what a senior editor knows (video editing, NOT motion graphics)

Numbers for silence/pacing/loudness live in `rules/editing-params.md`; slop in `rules/ban-list.md` §9.

## 1. Why a cut works (Walter Murch, *In the Blink of an Eye*)
Rank when choices conflict: **Emotion 51 % > Story 23 % > Rhythm 10 % > Eye-trace 7 % > 2D plane 5 % > 3D space 4 %.**
Never sacrifice emotion/story for continuity. A cut is good when the viewer *wants* the next shot at that moment ("cut when the thought ends" — often right when a blink would happen).

## 2. Cut vocabulary (use deliberately, name it in the EDL)
| Cut | Use | Rule of thumb |
|---|---|---|
| Hard cut | Default | Cut on the end of a thought or on action |
| J-cut (audio leads) | Pull the viewer into the next scene | Next audio starts 0.3–1.5 s before its picture |
| L-cut (audio trails) | Let a line land over a reaction/B-roll | Previous audio continues 0.3–2 s over the new picture |
| Cut on action | Hide the cut inside movement | Cut 2–3 frames after motion starts; continue it in the next shot |
| Match cut (shape/motion/sound) | Link two ideas | Match position in frame within ~5 % |
| Jump cut | Compress time in talking head | Change framing ≥ 10–20 % (punch-in) so it reads as intentional |
| Smash cut | Contrast / comedy | Loud→quiet or quiet→loud on the frame |
| Cutaway / insert | Show what's being said, hide edits | Lands on the word that names it |
| Montage | Time passing, energy | Cut on beat; vary shot length |
| Dissolve | Time/mood only | 12–24 frames; never as "smooth transition" default |

## 3. Story structure
- **Paper edit first**: transcript → pick lines → order → then touch footage. Edit on text (word timestamps), not by scrubbing.
- **Hook** (0–3 s): strongest claim or visual first; no greeting, no logo. **Re-hook** at ~30–40 % and before any drop-off point.
- **Shape**: setup → tension/question → payoff at 70–80 % → one-line close. Open loops ("in a minute I'll show…") must close.
- Long-form YouTube: a visual change every ~5–10 s; pattern interrupts (B-roll, graphic, angle, zoom, sound) every 20–40 s; chapters every 1–3 min.
- Kill your darlings: if a line doesn't move story or emotion, cut it even if it's good.

## 4. Talking-head polish
- Remove breaths only when they're loud; keep natural pauses (0.2–0.3 s) — over-tight edits sound robotic.
- Two framings (wide/tight, 10–20 % apart) and alternate on *semantic* cuts; slow 2–4 % push between cuts.
- Eye-line and head position continuous across jump cuts (punch-in hides mismatches).
- B-roll covers bad jump cuts, stumbles and abstract claims; it must *show the noun being said*.
- Room tone under every edit — never digital silence (−∞) in a speech track.

## 5. Sound (half of the edit)
- **Dialogue chain** (in order): voice isolation if noisy (ElevenLabs Voice Isolator) → high-pass 70–90 Hz → de-noise → EQ (cut mud 200–400 Hz if boomy, presence +2–3 dB at 3–5 kHz) → de-ess 5–8 kHz → compressor 3:1, 3–6 dB GR → limiter → loudness −14 LUFS (social/YouTube), TP ≤ −1 dBTP.
- **Audio crossfades** 2–4 frames on every dialogue cut to kill clicks.
- **Music**: choose by energy curve, cut music on bar lines (4 beats), duck 12–18 dB under speech, swell into payoff, hard stop or button ending (no fade-out unless it's a mood).
- **SFX** support visual events (≤ ±2 frames), sparse; risers before reveals, whoosh only on real fast motion, impacts on landings. Generate with ElevenLabs sound effects; prefer subtle.
- Sound leads picture: an audio hit 1–2 frames before the visual reads as in sync.

## 6. Colour
Order: **correct → match → grade.** Exposure/white balance per clip → match shots in a scene → one look on top.
- Skin tones on the vectorscope skin line; never grade skin off-hue.
- ffmpeg: `eq` (contrast/brightness/saturation), `colorbalance`, `colortemperature`, `lut3d=file.cube`, `curves`.
- Social looks: slightly lifted contrast, +5–10 % saturation, warm mids; keep blacks ≥ ~16 (no crushed detail on phones).

## 7. Formats & delivery
| Platform | Frame | fps | Length sweet spot | Loudness |
|---|---|---|---|---|
| Reels / TikTok / Shorts | 1080×1920 | 30 (or source) | 20–60 s | −14 LUFS |
| YouTube long | 3840×2160 or 1920×1080 | source (24/25/30/60) | as long as it holds | −14 LUFS |
| Podcast/video podcast | 1920×1080 | 30 | — | −16 LUFS |
Export: H.264 high, yuv420p, CRF 16–18 (or 12–20 Mbps 1080p), AAC 320k 48 kHz; keep a ProRes/intermediate master.

## 8. Short-form specifics (2026)
- Cut on idea boundaries; talking-head median 2–5 s; nothing unchanged > 5 s.
- Captions: 1–4 words, one style, one accent, inside the safe box, proofread.
- Hook visual in frame 1 (works muted); payoff before the loop point; end so the loop re-starts naturally.
- Clean > clone: the 2021 meme-SFX + emoji look reads as content farm now.

## 9. The editor's QA pass
Watch once at full speed without stopping (feel), once muted (does the picture tell it?), once audio-only
(does the sound tell it?), then the technical QA in `rules/qa-checklist.md`.

## 10. Where the deep skills are
- `short-editing` (Melvynx engine: talking head → paper-style short, captions, −14 LUFS) — vertical shorts.
- `steal` — measure another creator's style with ffmpeg and turn it into a reusable style.
- `clips` — long video → standalone 20–60 s shorts. `broll` — searchable B-roll library.
- `captions-overlay` (HyperFrames caption doctrine).
- ElevenLabs: `elevenlabs-speech-to-text` (Scribe v2, word timestamps), `elevenlabs-voice-isolator`,
  `elevenlabs-sound-effects`, `elevenlabs-music`, `elevenlabs-text-to-speech`, `elevenlabs-dubbing`.
