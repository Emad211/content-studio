---
name: visual-research
description: Before designing any motion graphic or edit, gather and STUDY real visual references for the topic — search Pinterest (and other sources) for "<topic> motion graphics", download the videos/images, watch them as contact sheets, measure cut rhythm and palettes, separate pro work from slop, and write a moodboard with numeric lessons. Use at the start of every motion-graphics job, when the user names a topic/industry/style, or says "find references", "moodboard", "inspiration", "پینترست", "رفرنس".
---

# Visual research — learn from real references before designing

Goal: never design from imagination alone. Every job starts from 8–15 real references, measured.

## 1. Queries (3–5 per job)
Build from topic × format × style, e.g. for topic "programming":
- `motion graphics programming`, `<topic> explainer animation`, `<topic> motion design 9:16`,
  `<topic> kinetic typography`, `<brand-style word> motion design` (e.g. "isometric", "swiss", "collage").
Add a slop-avoiding word when results are generic: "studio", "brand film", "motion design reel".

## 2. Collect from Pinterest (no login needed — tested 2026-10-27, works without VPN)
1. Open `https://www.pinterest.com/search/pins/?q=<query>` in the in-app browser
   (`mcp__Claude_Browser__navigate`) or Playwright MCP. Ignore the login modal; results load behind it.
   If a "Less AI" filter chip is present, click it.
2. Run the collector JS: `py -3.12 tools/pinterest_fetch.py --print-js` → paste into
   `javascript_tool`. It scrolls, then returns JSON with HLS video URLs
   (`v1.pinimg.com/videos/iht/hls/…m3u8`) and 736x images.
3. Save the JSON to `references/moodboards/<topic>/refs.json`, then
   `py -3.12 tools/pinterest_fetch.py references/moodboards/<topic>/refs.json --out references/moodboards/<topic> --max 12`
   → downloads `v*.mp4`, `i*.jpg`, makes `sheet_v*.png`, writes `analysis.json` (shot lengths, cuts/min, palette, luma).

Browser choice: in-app browser, Playwright MCP, or **Claude in Chrome** (the user's real Chrome — best when
Pinterest needs a logged-in session or shows more results there; read-only, never post/save/follow).
Browser-free alternative (installed in `$STUDIO_TOOLBOX\venv-light`):
`$STUDIO_TOOLBOX\venv-light\Scripts\pinterest-dl search "<query>" -o references/moodboards/<topic> -n 40 --video --caption json`
— tested by the research agent: images + HLS videos + JSON sidecars with descriptions. Then run
`tools/ref_analyze.py` / `tools/contact_sheet.py` on the mp4s. Keep it low-volume (Pinterest ToS
forbids bulk scraping): a few queries × ≤40 pins, no login, study-only.

Other sources, ranked (details + commands: `references/research/reference-gathering.md`):
1. Dribbble via `https://r.jina.ai/https://dribbble.com/search/<q>` → shot mp4s on cdn.dribbble.com
2. Are.na open API (curated "motion graphics" channels; use a plain curl User-Agent)
3. YouTube showreels via `yt-dlp "ytsearch5:<q> motion design reel"`
4. LottieFiles (animation as JSON — needs Playwright for the download link), CodePen (animation code)
Vimeo downloads are blocked from this IP; Savee/Cosmos need login.

## 3. Study — actually look
- `Read` every `sheet_v*.png` and `i*.jpg`. For each reference write one row: what it is, PRO / OK / SLOP
  verdict with the reason, and the measured numbers (median shot length, cuts/min, palette shares).
- Judge with `rules/ban-list.md`. Typical slop in search results: stock "code on blue screen",
  particles added for energy, generic dark IDE screenshots, emoji props, neon glow without story.
- Extract techniques you could BUILD in code (e.g. variable-font width ripple, repetition grids,
  isometric cable systems, collage cut-outs, monochrome palettes).

## 4. Write the moodboard
`references/moodboards/<topic>/NOTES.md`: table of refs + "Lessons (codeable)" list with numbers.
Then pick 2–3 refs as the north star for the job, and copy their numbers (shot length, palette
structure, type pairing) into the job's storyboard / STYLE.md. Show the user the chosen refs'
contact sheets before the storyboard.

## 5. Grow the studio
- A technique that worked → add it to the matching `styles/<name>/STYLE.md` or a new style.
- A new slop pattern → add it to `rules/ban-list.md`.
- Keep downloads personal: references are for study only — never publish, re-upload or copy them.
  Delete large videos after the job if disk matters; keep sheets + NOTES.md.

Existing moodboards: `references/moodboards/programming/`, `references/moodboards/kinetic-typography/`.
