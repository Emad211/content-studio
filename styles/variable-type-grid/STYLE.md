# Variable type grid (kinetic typography)
Source: measured Pinterest refs (`references/moodboards/kinetic-typography`, v02 v03 v07). 
## 1. Medium
One word repeated in 8–12 rows filling the frame; variable-font axes do the animation.
## 2. Palette (hex)
Exactly 2 colours per scene (bg + fg). Showreel: change the pair per scene. Refs: pink #f5b7cf + red #e4293f; black + white.
## 3. Colour logic
Depth from filled vs outline vs ghost (low-opacity) copies of the same word — never shadows/glow.
## 4. Easing
`(0.65,0,0.35,1)` in-out for axis waves; snaps `(0.05,0.7,0.1,1)` for word swaps.
## 5. Timing (frames)
Row phase offset 2–4 frames; one word ≈ 1 s scene for fast reels (49 cuts/min measured), 2.5–4 s loops for calm pieces.
## 6. Shot linking / transitions
Hard cuts on the beat; or the last row's stretch becomes the next word's first row.
## 7. Texture
None. Flat.
## 8. Frame rate
60 fps for smooth axis waves; 15 fps stepped variant for a raw feel.
## 9. Ban list
Gradients on type, glow, more than 2 colours per scene, non-variable fonts faked with scaleX (distorts strokes).
---
Stack: HyperFrames + GSAP animating `font-variation-settings` (wdth, wght, slnt). Fonts with wide axes: Anybody, Roboto Flex, Big Shoulders, Bricolage Grotesque, Unbounded.
Best for: hooks, titles, announcements, music-driven type.
