---
name: motion-graphics
description: Make studio-grade motion graphics (teasers, logo stings, explainers, data stories, product/UI demos, social captions, loops) as deterministic code rendered to MP4, using our locked styles, brand files and QA gates. Use whenever the user asks for a motion graphic, animation, intro, teaser, sting, explainer video, animated chart, or kinetic typography.
---

# Motion graphics — studio workflow

Read `CLAUDE.md` first. Rules live in `rules/`, styles in `styles/`, brands in `brand/`.
Craft numbers: `references/research/craft-rules.md`. Start every job with the `visual-research`
skill (moodboard of measured references) unless a fitting moodboard already exists.

## 0. Intake — ONE message, all questions

Ask these together (skip what the user already gave):
1. Goal, audience, platform, and duration (seconds).
2. Exact on-screen text (headlines, numbers + their source).
3. Loop or not.
4. Brand: which `brand/<name>` — or colours (hex) and fonts.
5. Media: pure code, or with footage/images/logo (paths in `inbox/`)? Music/beat track?
6. Style: a `styles/<name>` or "suggest 2–3". Aspect ratio (16:9, 9:16, 1:1).

## 1. Lock the look

- Load `styles/<name>/STYLE.md`. If the brand defines a palette, it replaces the style palette but
  the style's colour *logic* (e.g. "signal colour on exactly one element per shot") stays.
- New style? Copy `styles/_TEMPLATE/STYLE.md` and fill all 9 parts with numbers before coding.
- Load `rules/ban-list.md` (global) + the style's own ban list.

## 2. Storyboard table (before code)

| # | Start | End | Visual | Text on screen | Motion (curve, frames) | Transition out |
|---|---|---|---|---|---|---|

- Text duration ≥ 0.3 s per word and ≥ 1 s total.
- One idea per shot. Social: hook in second 1, readable with sound off.
- If there is music, cut/transition on beats (get BPM or beat times first).

## 3. Engine + specialist skill

**Default engine: HyperFrames** (HTML + GSAP → deterministic MP4, Apache-2.0, installed in
`$STUDIO_TOOLBOX\node`). Load `hyperframes` + `motion-doctrine` FIRST, then:

| Need | Skill / engine |
|---|---|
| Any multi-scene piece | `motion-doctrine` (one continuous camera move), `cut-the-curve` (seams, waterfall entry), `seam-craft` |
| Named visual (chart, glitch, title, 3D, map, transition) | `hyperframes-registry` (~450 blocks) before hand-building |
| Big-word videos | `kinetic-typography` (+ variable-font lessons in `references/moodboards/kinetic-typography/NOTES.md`) |
| Statistics / trends | `data-story-charts` |
| Systems, APIs, pipelines, AI agents (programming topics!) | `system-diagram-animation` |
| Characters | `3d-toy-character`, `hand-drawn-cartoon` |
| UI / product demos with a pointer | `oversized-cursor` |
| React project or Remotion components | Not bundled (Remotion skills have no open license; install `remotion-dev/skills` yourself if you hold a Remotion licence). Default: `remotion-to-hyperframes` |
| Vector animation for web/app, logo stings | `text-to-lottie` |
| Real 3D (products, cameras, materials) | Blender (`$STUDIO_TOOLBOX\blender`, `blender-mcp`) → render frames → composite |
| Math / algorithms | Manim (`$STUDIO_TOOLBOX\venv-light`) |
| Port existing animation | `remotion-to-hyperframes` |

Audio for motion pieces = ElevenLabs: VO `elevenlabs-text-to-speech`, music `elevenlabs-music`
(composition plan timed to the storyboard), hits `elevenlabs-sound-effects`.
Imported skills' own house defaults (fonts, palettes) do NOT override our art direction + ban list.

Single-file HTML pattern (default):
- `window.renderFrame(f)` draws frame `f` purely from `t = f / FPS`. No `Date.now()`, no
  `Math.random()` without seed. Live preview uses rAF but calls the same `renderFrame`.
- Capture frames headless (Playwright/Puppeteer) to `frames/%05d.png`, then
  `ffmpeg -framerate FPS -i frames/%05d.png -c:v libx264 -pix_fmt yuv420p -crf 16 out.mp4`,
  then mux audio with `-shortest`.
- Load fonts before frame 0 (`document.fonts.ready`) — fallback fonts are a QA failure.

## 4. Gates (do not skip)

1. **3 stills** (key frames of the hardest shots) → show the user → approval.
2. Full render at preview quality → `py -3.12 tools/contact_sheet.py <video> --every 1  (or --bpm <tempo>)`
   → open the PNG and go through `rules/qa-checklist.md`. Fix, re-render.
3. Final render → pacing check (shot lengths vs storyboard, beats) → for loops, pixel loop check
   (`py -3.12 tools/contact_sheet.py <video> --loop-check`).
4. Deliver path + short report: what was checked, what was not.

## 5. After delivery

- Keep `projects/<slug>/STATE.md` updated (decisions, file map, open issues).
- If the user approves the result: copy to `samples/<slug>/` with `recipe.md`
  (template in `samples/_TEMPLATE/recipe.md`). If a new technique worked, add it to the style file
  or `rules/`.
