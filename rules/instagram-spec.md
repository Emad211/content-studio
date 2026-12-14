# Instagram Reels spec: the ONE source of truth (2026-11-28)

Every other doc, skill, persona and tool points here instead of repeating numbers. If a number here changes, it changes only here (and in `tools/ig_safe_check.mjs`, which enforces it).

## Frame and safe zones (1080x1920)
| Zone | Box (px) | Rule |
|---|---|---|
| Top UI (Reels header) | y 0-200 | no text |
| Bottom UI (name, follow, caption, audio, progress) | y 1530-1920 | no text, no key object |
| Right icon column | x 960-1080, y 950-1530 | no text |
| Side margin | 60 px each side | hero text/cards stay inside |
| Captions on face shots | y 1440-1517 (on the beard, under the mouth) | Vazirmatn 900, 64 px |
| Grid crop (profile) | centre 1080x1350 | cover's title + hero object live here |
Environment that is meant to bleed (floor plans, backdrops) is marked `data-bleed`. Hero cards and text never touch the frame edge.
Gate: `node tools/ig_safe_check.mjs <project>` exits 0.

## Detail that survives the re-encode
- Text ≥ 36 px; mono labels ≥ 28 px; headline ≥ 72 px; body ≥ 56 px.
- Lines and borders ≥ 3 px. No 1 px hairlines.
- No grain, noise or `feTurbulence` layers in deliverables. (Banding fix = lift the darkest ink or use flat fields, NOT dither.)
- Darkest ink behind text: `#111316` or lighter. No large smooth near-black gradients.
- Fine patterns (grids, floor plans, small type) never move fast across the full frame.

## Render and master
- HyperFrames: `hyperframes render . -q delivery --video-frame-format png` (default `looks` extracts footage as JPG).
- Master: `tools/ig_export.py`: 1080x1920, 30 fps CFR, H.264 High 4.1, yuv420p, BT.709, GOP ~2 s, CRF 15 capped 25 Mbit/s, AAC 48 kHz, +faststart.
- Loudness: -14 LUFS integrated, true peak ≤ -1 dBTP (social). Podcasts/long YouTube: -16 LUFS.
- Before posting: `tools/ig_preview.py <master> --auto 6`: look at the worst frames.

## Upload (where post 5 most likely lost its quality)
The simulated Instagram encode of post 5 kept SSIM ≥ 0.96 even at 720p, so Instagram's own encode was not the main loss. Suspects, in order:
1. The phone app's upload setting: Instagram › Settings › Data usage and media quality › **Upload at highest quality: ON**. Off = the app downsizes before upload.
2. Posting over mobile data or a weak VPN: upload on stable Wi-Fi.
3. A master that was only ~5 Mbit/s (post 5): export with `ig_export.py`.
Prefer uploading the master file untouched (no re-save through a gallery editor). After posting, check the reel on the phone at 1 h against the master.

## Captions (post text)
`brand/caption-playbook.md` + `tools/caption_fa.py` (Reels fold ≈ 40 characters, one ask, 3-5 hashtags, no URL, ZWNJ).
