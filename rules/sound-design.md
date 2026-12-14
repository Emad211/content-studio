# Sound design rules (music, SFX, mix)

Imported 2026-12-01 from Barty-Bart/motion-graphics `skills/sound-effects` (MIT), herk-edit-kit `docs/EDITING-PLAYBOOK.md` (MIT)
and howseen-ai/claude-motion-design (MIT), adapted to our reels. Loudness targets stay in `rules/instagram-spec.md` (single source).
Library: `references/meme-library/` (sound-design/, meme-audio/, video/sfx/), each with INDEX.csv.

## Priority and levels
- Voice > SFX > music. Never fade the last spoken word.
- Music bed about **11 dB under the voice** (working range 9-14 dB), ducked under speech (sidechain). First 1-2 s may be quieter; the beat can land on the second line.
- SFX gain 0.04-0.3 (about −28 to −10 dB) relative to full scale before the master loudnorm. A reveal impact is the loudest SFX; UI ticks are the quietest.
- Master: two-pass loudnorm to the spec target. **Measure the final encoded MP4, stereo**, not the WAV (a mono file reads 3 dB lower). Also check true peak after AAC (aim ≤ −1.5 dBTP for headroom).

## Where sounds go (cue → library folder)
| Cue | Folder | Timing |
|---|---|---|
| Spatial move, camera move | sound-design/whoosh | starts **2 frames early**; length matches the move |
| Scene cut (only real moves, not every cut) | sound-design/whoosh or transition | 2 frames early |
| Element appears | sound-design/ui (pop) | on the frame |
| Click / small UI | sound-design/ui (click, tick) | on the frame, very quiet |
| Typing | sound-design/ui (typing) | trimmed to the typing duration, follows the per-character rhythm |
| Build-up | sound-design/riser | **ends** on the next hit |
| Reveal / payoff | sound-design/impact | loudest SFX |
| Success / check | sound-design/ui (ding) | one short warm tone |
| Error / tech failure | sound-design/glitch or meme-audio (windows error) | on the frame |
| Meme beat | meme-audio/* | once or twice per reel at most |

- **Place every SFX by its measured peak** (argmax of |signal|), not by the file start.
- SFX follow visible actions, not every cut. No whoosh on every cut.
- Banned: laser zaps, pitch-drop plops, sci-fi chirps, constant risers.
- Repeated items (a list of 5 panes) use different files of the same family so it does not sound like a percussion loop.

## Music
- Pick by mood: darker confident beat for claims and news; lo-fi or chill for methods and tutorials.
- Only licences that allow Instagram: our `sound-design/music-beds/` (Pixabay / Mixkit / YouTube no-attribution), or our own generated pad. Never commercial songs.
- Find the drop by energy (per-bar low and full band energy, then 20-50 ms windows), never trust an auto beat grid; librosa often locks onto the off-beat. Low-pass < 120 Hz and check kicks against the grid for the first 4 bars.
- Hard cuts and reveals land on a beat: change the animation timing, or shift where the song starts (pick the offset with the smallest cut-to-beat error, report it in ms).
- Licence check before every final export, for the files this video actually uses.
