# Moodboard: "kinetic typography motion design" (Pinterest, 2026-10-27)

7 videos + 3 stills. Contact sheets `sheet_v*.png`, numbers in `analysis.json`.

| # | What it is | Measured / observed |
|---|---|---|
| v01 | Long dark showreel (96 s) | median shot 3.7 s, dark #1c1c1c |
| v02 | "PUSH / PULL" loop, square | 1 shot 29 s seamless loop; pink #f5b7cf bg + red #e4293f + pale pink — 2 colours. Letters stretch horizontally (wide variable-font axis) and slide; the outline/ghost word sits behind the solid word |
| v03 | "EXTEND ×3" loop, square | black + white only; three lines of condensed type, each line stretches/skews independently, returns to the rest state every ~4 s (perfect loop) |
| v04 | Red agency reel (Jakarta), 9:16 | 6 shots, median 2.7 s; red #bb0000 + off-white #f3f3f3; serif + grotesk + italic mix, cut-out paper plane photo, grid lines, letters drift in from scattered positions |
| v05 | Dark purple text on black, 16:9 60 fps | single shot |
| v06 | Magenta monochrome, 15 fps (stepped feel) | single shot |
| v07 | Fast type showcase, 9:16 60 fps | 23 shots, median 1.0 s, 49 cuts/min. Each word gets its own scene: word repeated in a grid that fills the frame, alternating filled/outline, variable width/weight rippling down the rows, one bg + one fg colour per scene |

## Lessons (codeable)
- **Variable fonts are the core tool**: animate `font-variation-settings` (wdth, wght, slnt) per line/letter with stagger → stretch, squash, ripple. Pick fonts with wide axes (e.g. Anybody, Big Shoulders, Roboto Flex, Bricolage Grotesque, Unbounded, Fraunces).
- **Repetition grids**: one word repeated 8–12 rows filling the frame; animate a wave through the rows (phase offset per row 2–4 frames).
- **Filled vs outline vs ghost** alternation gives depth without shadows or glow.
- **2 colours per scene** (bg + fg), change the pair per scene for a showreel; never gradients on type.
- Loops: return every element to rest state; 2–4 s cycles.
- Mixed type: serif italic for emotion words + grotesk for structure (v04, also seen in programming/v10).
- Fast showcase pace: 1 word ≈ 1 s scene; calm brand pace: 2.5–3 s.
