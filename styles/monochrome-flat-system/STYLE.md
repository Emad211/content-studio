# Monochrome flat system
Source: measured refs `programming/v06` (greens), `programming/v08` (purples).
## 1. Medium
Flat isometric/2D icons and panels, all in one hue family; panels slide in a grid (bento-like motion, not static bento).
## 2. Palette (hex)
5–6 tints of ONE hue (refs greens #002918 #006134 #0d9a54 #81c671 #bbee6e; purples #5e06c9 #a269da) + white for text.
## 3. Colour logic
Darkest tint = background, lightest = the one focal element; hue never changes inside a piece.
## 4. Easing
`(0.4,0,0,1)` panel slides; `(0.05,0.7,0.1,1)` icon pops.
## 5. Timing (frames)
Panels slide 12–18 frames, staggered 3–4; shot ~2–3 s.
## 6. Shot linking / transitions
Panels split/slide to reveal the next panel (grid wipe).
## 7. Texture
None, or subtle grid lines one tint off the bg.
## 8. Frame rate
24–30 fps.
## 9. Ban list
A second hue family, gradients, drop shadows, emoji icons.
---
Stack: HyperFrames + SVG + GSAP. Best for: fintech, SaaS features, brand systems.
