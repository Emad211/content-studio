# QA checklist

Run on the contact sheet (`tools/contact_sheet.py`) before the final render, and again on the final file.

## Motion graphics
- [ ] Storyboard timings match the render (shot starts/ends within ±2 frames)
- [ ] Art direction written before code; fingerprint differs from last 3 in `rules/fingerprint-ledger.md` on ≥3 axes
- [ ] Text: no overlaps, hold ≥ max(0.8 s, 0.3 s × words), ≤17 chars/s, readable size, correct font (no fallback)
- [ ] ≤3 elements moving at any frame; one focal point per frame (squint test on a 10 % downscale)
- [ ] Contrast ≥4.5:1 (≥3:1 large); no >3 flashes per second
- [ ] Hero object visible in every mid-action still (nothing covers it from the camera side)
- [ ] Rendered file measured: -14 LUFS ±1 (loudnorm after render if not), then spot-check one still per scene
- [ ] No black / empty frames, no missing assets
- [ ] Colour logic respected (e.g. signal colour on exactly one element per shot)
- [ ] Every motion uses the style's curve and frame budget (`rules/frame-budget.md`)
- [ ] Nothing from `rules/ban-list.md` or the style's own ban list
- [ ] Safe area respected: `node tools/ig_safe_check.mjs <project>` exits 0 (no OFF-FRAME, no UI-ZONE). Hero cards and text stay fully inside the frame with ≥ 60 px side margin; only environment (floor plans, backdrops) may bleed, marked `data-bleed`. Never put `data-layout-ignore` on a container (post 5: it hid the whole 3D world from every layout check)
- [ ] Numbers match their source exactly
- [ ] Pacing: cuts/transitions land on beats (if music); no shot longer than its idea needs
- [ ] Loops: first and last frame pixel-identical (`contact_sheet.py --loop-check`)
- [ ] Render is deterministic (render twice → same frames)
- [ ] RTL text (L45): isolate numbers and symbols (e.g. `×0.1`, `−45.9%`, `×1 قیمت کامل`) with `direction:ltr` spans or LTR marks so they never reverse inside RTL containers

## Video editing
- [ ] No clipped consonants at cut points (listen to every cut)
- [ ] No jump that breaks a sentence's meaning
- [ ] Face never cut at the top of the head in vertical crops
- [ ] Loudness -14 LUFS ±1 (social; -16 podcasts), true peak ≤ -1 dBTP, music ducked under speech
- [ ] Captions in sync (word-level), no typos, inside safe area
- [ ] Overlays aligned, transparent edges clean (no halo)
- [ ] Output spec: resolution, fps, codec, pix_fmt yuv420p, audio 48 kHz
- [ ] Natural grade first (L30): default to real footage + one global grade; avoid heavy simulated relight or matte halos unless requested after seeing a natural cut
- [ ] No ESRGAN on text/screens (L31): upscale screen/terminal shots with plain Lanczos only, never Real-ESRGAN (it invents glyphs)
- [ ] No frontal dissolve (L32): never dissolve between two near-identical frontal shots (ghost face); use a hard cut or dip through dark

## Instagram delivery (lesson from post 5, 2026-11-27: looked soft on Instagram, cards cut by the frame)
Instagram re-encodes every reel to a few Mbit/s. Detail that is fine in our master turns to mush there. Design for the re-encode, not for the master.
- [ ] Text ≥ 36 px (mono labels ≥ 28 px). Post 5 had 26 of 48 font sizes under 28 px: all unreadable on the phone.
- [ ] Lines and borders ≥ 3 px. No 1 px hairlines (post 5 had 23).
- [ ] No grain or noise overlays (they spend the bitrate on noise in every frame). Paper texture = a static image at ≤ 2 %, or nothing.
- [ ] No large smooth near-black gradients (they band and block). Prefer flat fields; darkest ink behind text ≥ #111316 (BRAND.md). Numbers live in `rules/instagram-spec.md`.
- [ ] Fine patterns (grids, floor plans, small type) never move fast across the whole frame; push in on ONE hero object instead.
- [ ] Render: `hyperframes render . -q delivery --video-frame-format png` (default `auto` extracts our footage as JPG).
- [ ] Master: 1080x1920, 30 fps, H.264 High, yuv420p, BT.709, AAC 48 kHz. Check bitrate with ffprobe (post 5 left at 5 Mbit/s; aim 15-25).
- [ ] Phone before upload: Instagram > Settings > Data usage and media quality > "Upload at highest quality" ON; upload on Wi-Fi.
- [ ] After posting: watch it on the phone at 1 h; screenshot 3 frames with dense text and compare to the master.

See also `rules/edit-qa.md` (cuts, lip sync, caption placement, pops/loop scans) and `rules/sound-design.md` (SFX cue map, music level, licences).
