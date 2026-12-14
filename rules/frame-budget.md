# Frame budgets, easings and FPS

Numbers from the AwesomeClaude style system (see `references/research-media/chart-frame-budget.png`).
Frame counts assume the style's FPS (usually 30 or 60 for code motion, 24 for camera).

## Default motion tokens (cross-verified: Material 3, IBM Carbon, Fluent, NN/g — see `references/research/craft-rules.md` §1)

Use these unless the style overrides them. Exits are 20–40 % shorter than entrances; duration grows with distance.

| Role | Easing | ms | Frames @30 | @24 | @60 |
|---|---|---|---|---|---|
| Micro (icon, chip, underline) | `(0, 0, 0, 1)` | 200 | 6 | 5 | 12 |
| Element enter | `(0.05, 0.7, 0.1, 1)` | 400–500 | 12–15 | 10–12 | 24–30 |
| Hero / title enter | `(0.05, 0.7, 0.1, 1)` | 600–800 | 18–24 | 14–19 | 36–48 |
| Exit | `(0.3, 0, 0.8, 0.15)` | 200–250 | 6–8 | 5–6 | 12–15 |
| Reposition (stays on screen) | `(0.4, 0, 0, 1)` | 400–500 | 12–15 | 10–12 | 24–30 |
| Camera drift / push | `(0.4, 0, 0.2, 1)` | 700–1000+ | 21–30+ | 17–24+ | 42–60+ |
| Carbon productive / expressive | `(0.2,0,0.38,0.9)` / `(0.4,0.14,0.3,1)` | — | — | — | — |

Remotion: `Easing.bezier(x1,y1,x2,y2)`. After Effects: out-influence = x1·100 %, in-influence = (1−x2)·100 %.
Spring overshoot ≤ 4–8 %, spatial only. Stagger 3–6 frames for cards, 1–2 for fine items; group ≤ 0.5 s.
Beat sync: cut frame = `round(n · fps · 60 / BPM)` (never accumulate rounded durations).

## Style-specific easing library (from the 17 AwesomeClaude styles)

| Name | Curve | Use |
|---|---|---|
| swiss-snap | `cubic-bezier(0.7, 0, 0.2, 1)` | Swiss / editorial wipes and reveals |
| soft-back | `cubic-bezier(0.34, 1.56, 0.64, 1)` | Flat vector pop-in, settles in 12 frames |
| long-tail | `cubic-bezier(0.16, 1, 0.3, 1)` | Dark keynote, slow calm moves over 30–45 frames |
| linear | `linear` | Drawing strokes, line draws (~800 px/s at 1080p) |
| ease-out | `cubic-bezier(0, 0, 0.2, 1)` | Bar growth from baseline (20 frames) |

## Motion durations (frames)

| Motion | Frames |
|---|---|
| Dark keynote move | 30–45 |
| UI cursor travel (on a curve) | 20–30 |
| Shape morph | 18–30 (then hold ≥ 1 s) |
| Watercolour bloom | 15–25 |
| Data bar growth | 20 |
| Flat vector pop / settle | 12 |
| HUD number scramble before lock | 6–10 |
| Pause before a UI click | 8 |
| Social caption pop (scale overshoot) | 6 |
| Anticipation (opposite direction) | 4–6 |
| Stagger between group members | 2–4 (3 is a good default) |
| Isometric drop delay | 3 |

## FPS as an artistic choice

| FPS | Use |
|---|---|
| 60 | Living UI / screencasts (smooth) |
| 24 | Camera moves, cinematic, hand-drawn "on twos" (draw at 12) |
| 12 | Paper cut-out, risograph, watercolour line boil, stop-motion feel |
| 8–12 | Pixel-art sprites |

## Pacing rules
- Text on screen ≥ 0.3 s per word and ≥ 1 s total.
- Living UI: one action every 3–4 s.
- Data story: one chart per screen.
- Social: hook in the first second, 1–4 words per caption phrase.
