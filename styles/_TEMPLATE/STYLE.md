# <Style name>

> Fill every part with numbers. If a part says "nice", "clean" or "modern", it is not finished.

## 1. Medium (one sentence)
e.g. "Risograph print, two inks on warm paper."

## 2. Palette (hex)
(The example below is the research's — it is also the cliché anti-slop default. Don't reuse it blindly; see ban list C4/G2.)
| Role | Hex |
|---|---|
| Background | #f5f2ea |
| Ink / text | #111111 |
| Signal | #e63323 |

## 3. Colour logic
e.g. "Signal colour on exactly ONE element per shot." Brand palette (from `brand/`) may replace hexes, never this logic.

## 4. Easing
e.g. `cubic-bezier(.7,0,.2,1)` for all moves; `linear` only for line draws.

## 5. Timing (frames)
e.g. stagger 3 frames between groups; morphs 18–30 frames; hold ≥ 1 s on final shapes.

## 6. Shot linking / transitions
e.g. wipe or clip reveal in, hard cut out; or "one shape grows into the next background".

## 7. Texture
e.g. plate misregistration 2–4 px; noise seeded by frame number; paper grain always on.

## 8. Frame rate (artistic choice)
e.g. 12 fps for paper, 24 on twos for hand-drawn, 60 for UI.

## 9. Ban list (style-specific)
e.g. no shadows, no gradients, no springs.

---
Stack: <Canvas 2D / SVG / GSAP / Three.js / p5.js / WebGL / Remotion …>
Best for: <use cases>
Samples using this style: <links to samples/…>
