# Timing, easing and property tables

Imported 2026-12-01. Sources: LottieFiles/motion-design-skill `reference/timing-easing-tables.md` and
`property-selection.md` (MIT), plus the measured motion rules from howseen-ai/claude-motion-design (MIT).
Studio rules win where they disagree: restraint, no idle wobble, no bounce on everything (`rules/ban-list.md`).

## Duration by element (at 30 fps: 1 frame = 33 ms)
| Element | ms | frames |
|---|---|---|
| Micro feedback (tick, dot) | 80-120 | 3-4 |
| Chip / small label | 120-180 | 4-5 |
| Icon change | 150-250 | 5-8 |
| Card / pane enter or exit | 200-350 | 6-11 |
| Panel / big card | 300-400 | 9-12 |
| Scene change | 400-600 | 12-18 |
| Dramatic reveal (the payoff) | 600-1200 | 18-36 |
| Ambient drift | 2000-20000 | n/a |

- Distance scaling: 50 px ×0.8 · 100 px ×1.0 · 200 px ×1.3 · 300 px ×1.5 · 400 px ×1.6 · full screen ×1.8-2.0.
- **Exit = 65-75 % of the entrance.**
- Stagger: micro 20-40 ms, standard 50-100 ms, dramatic 100-200 ms. **Total stagger < 500 ms.** Word-by-word text rise: 55 ms per word.

## Easing
- Direction: entrance = ease-out · exit = ease-in · on-screen move = ease-in-out · loop = sine · rotation/progress = linear.
- Named curves: standard `(0.2,0,0,1)` · emphasized entrance `(0.05,0.7,0.1,1)` · accelerate exit `(0.3,0,1,1)` ·
  decelerate `(0,0,0,1)` · gentle ambient `(0.4,0,0.2,1)` · LinkedIn-loop pair `(.6,0,.2,1)` and `(.2,.8,.2,1)`.
- Overshoot budget: success 5-10 % · feedback 2-5 % · error 0 % · premium 0 % · celebration 15-25 % (rare here).
  Bounce `(0.175,0.885,0.32,1.275)` and elastic `(0.68,-0.55,0.265,1.55)` are banned except one celebration moment per reel.
- Material feel: paper cards (our panes) ×1.0, 3-5 % overshoot · glass ×0.9, 0 % · smoke/gas ×2.0, 0 %.
- An easing solved by bisection returns ~1e-9 at x=0. Return exact 0 and 1 at the ends, or `if (e > 0)` guards fire early.

## Property choice
- Two properties per move is the sweet spot: the primary carries the meaning, the secondary adds polish.
- **Never opacity alone for an important change.** Pair it with position or scale.
- Entrance: position + opacity (avoid rotation). Exit: position + opacity (never scale up). Success: scale + colour.
  Error: position shake 300-400 ms + colour, never scale. Selection: scale + colour.
- Direction meaning: up = growth · down = settling · right = forward (in RTL Persian layouts, check this matches reading direction) · toward centre = focus.
- Animate only transform and opacity. Width, height, margin and box-shadow cause layout and paint jank.

## Camera and text (howseen, measured)
- Camera = one transform on a container, keys `[t, zoom, x, y]`. Interpolate **zoom in log space**. Never zoom in then out back to back.
- Beat punch: +0.012 scale per beat, +0.03 per bar after the drop, exponential decay. Our push-in per scene (1 → 1.022) is the restrained version of this.
- Masked text rise: translateY 105 % inside `overflow:hidden`, 55 ms word stagger.
- Flood/wipe from an object must clear the farthest corner (hypot to the 4 corners ×1.05) in 0.30-0.35 s.
- Motion blur: 180° shutter. Adaptive subframes: still = 1, ≤ 20 px/frame = 4, faster = ceil(px/5) up to 64. **Never blur across a hard cut.**
- Snapping reveals to a music cue: shift by ≤ 0.15 s (small entrances ≤ 0.10 s), never more.
- Nothing stays fully still for > 1 s unless it is a deliberate hold before the climax (see "Stillness before climax").
