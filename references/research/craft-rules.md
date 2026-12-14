# Craft Rules for Studio-Grade Motion Graphics

Research date: 2026-10-27. Purpose: turn professional motion craft into numeric, codeable rules.

## How to read this file

Every rule carries an evidence tag so you know how far to trust it.

| Tag | Meaning |
|---|---|
| **[P]** | Primary: read directly on the publisher's own page (design system, standards body, broadcaster, W3C, Apple, Netflix, BBC). |
| **[X2]** | Cross-verified: two or more independent sources agree. |
| **[S]** | Single source (usually a vendor or blog). Treat as a starting heuristic, not a law. |
| **[D]** | Derived: I computed it from other numbers in this file. Math is shown. |
| **[C]** | Studio convention: craft practice with no citable number. Kept because it is useful, but untested here. |

Frame conversions use 30 fps unless stated. 1 frame = 33.3 ms at 30 fps, 41.7 ms at 24 fps, 16.7 ms at 60 fps.

---

## 1. Motion systems: exact easing and duration numbers

### 1.1 Material Design 3 (Google) [P]
Source: https://m3.material.io/styles/motion/easing-and-duration/tokens-specs and https://m3.material.io/styles/motion/easing-and-duration/applying-easing-and-duration

Easing tokens (CSS cubic-bezier):

| Token | Value |
|---|---|
| standard | `cubic-bezier(0.2, 0, 0, 1)` |
| standard-decelerate | `cubic-bezier(0, 0, 0, 1)` |
| standard-accelerate | `cubic-bezier(0.3, 0, 1, 1)` |
| emphasized-decelerate | `cubic-bezier(0.05, 0.7, 0.1, 1)` |
| emphasized-accelerate | `cubic-bezier(0.3, 0, 0.8, 0.15)` |
| emphasized (true curve) | Android path `M0,0 C0.05,0 0.133333,0.06 0.166666,0.4 C0.208333,0.82 0.25,1 1,1` (a two-segment curve; CSS has no equivalent, so M3 says use `standard` as the fallback) |

Duration tokens (ms): short1-4 = 50, 100, 150, 200. medium1-4 = 250, 300, 350, 400. long1-4 = 450, 500, 550, 600. extra-long1-4 = 700, 800, 900, 1000.

M3's own suggested pairs:

| Use | Easing | Duration |
|---|---|---|
| Enters the screen | emphasized-decelerate | 400 ms |
| Exits the screen permanently | emphasized-accelerate | 200 ms |
| Begins and ends on screen | emphasized | 500 ms |
| Small utility (begin and end on screen) | standard | 300 ms |
| Small enter / exit | standard-decelerate / standard-accelerate | 250 / 200 ms |

Rules stated by M3:
- Duration scales with the area traversed: small element 200 ms, large 500 ms.
- Exits are shorter than entries ("they require less attention than the user's next task").
- Extra-long (700-1000 ms) is for "ambient transitions that don't involve user input." This matters for video, where nothing is waiting on a click. [P]
- Easing meaning: decelerate starts at peak velocity and lands softly. Accelerate ends at peak velocity, which signals "gone for good." An element that leaves but can return uses the symmetrical emphasized/standard curve and ends at rest.

M3 Expressive (May 2025) replaced these with springs. Web conversion table [P] (https://m3.material.io/styles/motion/overview/specs):

| Spring | Equivalent curve (x1, y1, x2, y2) | Duration |
|---|---|---|
| expressive fast spatial | 0.42, 1.67, 0.21, 0.90 | 350 ms |
| expressive default spatial | 0.38, 1.21, 0.22, 1.00 | 500 ms |
| expressive slow spatial | 0.39, 1.29, 0.35, 0.98 | 650 ms |
| standard default spatial | 0.27, 1.06, 0.18, 1.00 | 500 ms |
| fast / default / slow effects (fade, color) | 0.31,0.94,0.34,1.00 / 0.34,0.80,0.34,1.00 / 0.34,0.88,0.34,1.00 | 150 / 200 / 300 ms |

Rule: spatial motion (position, scale) may overshoot (y > 1). Effects (opacity, color) never overshoot (y <= 1). [P]

### 1.2 IBM Carbon [P]
Source: https://carbondesignsystem.com/elements/motion/overview/

| Curve | Productive | Expressive |
|---|---|---|
| standard (visible start to end) | `cubic-bezier(0.2, 0, 0.38, 0.9)` | `cubic-bezier(0.4, 0.14, 0.3, 1)` |
| entrance | `cubic-bezier(0, 0, 0.38, 0.9)` | `cubic-bezier(0, 0, 0.3, 1)` |
| exit | `cubic-bezier(0.2, 0, 1, 0.9)` | `cubic-bezier(0.4, 0.14, 1, 1)` |

After Effects influence values published by Carbon: standard productive out 20% / in 62%; expressive out 40% / in 70%; exit productive out 20% / in 0%; exit expressive out 40% / in 0%.

Duration tokens: fast-01 70 ms, fast-02 110 ms, moderate-01 150 ms, moderate-02 240 ms, slow-01 400 ms, slow-02 700 ms (background dimming).

Carbon rules:
- Productive = efficient and quiet. Expressive = rare, important moments. "Reserve expressive motion for occasional, important moments."
- Micro-interactions use ease-out and 90-120 ms.
- Duration is dynamic: bigger distance or size gives longer time, on a non-linear scale.
- Avoid curves that are "unnatural, distracting, or purely decorative."

### 1.3 Microsoft Fluent 2 [P]
Source: https://raw.githubusercontent.com/microsoft/fluentui/master/packages/tokens/src/global/durations.ts and curves.ts, plus https://fluent2.microsoft.design/motion

- Durations: ultraFast 50, faster 100, fast 150, normal 200, gentle 250, slow 300, slower 400, ultraSlow 500 ms.
- Curves: accelerateMax `(0.9,0.1,1,0.2)`, accelerateMid `(1,0,1,1)`, accelerateMin `(0.8,0,0.78,1)`, decelerateMax `(0.1,0.9,0.2,1)`, decelerateMid `(0,0,0,1)`, decelerateMin `(0.33,0,0.1,1)`, easyEaseMax `(0.8,0,0.2,1)`, easyEase `(0.33,0,0.67,1)`, linear `(0,0,1,1)`.
- Rule: "Linear easing ... use it only in cases that need a consistent rate, like rotations." Larger elements get more time.

### 1.4 Atlassian [P]
Source: https://atlassian.design/foundations/motion and /applying-motion (Early Access, so values may change)

- Durations: instant 0, xxshort 50 (list hover), xshort 100 (pressed, quick exits), short 150 ms.
- Curves: ease-out bold `(0, 0.4, 0, 1)` for panels and flags entering; ease-in-out bold `(0.4, 0, 0, 1)` for scaling modals; ease-in practical `(0.6, 0, 0.8, 0.6)` for exits; ease-out practical `(0.4, 1, 0.6, 1)` for hover and popups.
- Rule: match expression to frequency. High-frequency interactions get near-instant motion. Longer, expressive motion is for low-frequency moments (onboarding, milestones).
- Rule: "Open and exit elements from where they belong." Motion keeps a spatial anchor to its source.

### 1.5 Apple [P for HIG text, P for WWDC23 notes]
Sources: https://developer.apple.com/design/human-interface-guidelines/motion and https://wwdcnotes.com/documentation/wwdc23-10158-animate-with-springs/

- HIG gives no millisecond tokens. It gives principles: purposeful, brief and precise feedback, avoid motion on frequent interactions, let people cancel motion.
- Springs are defined by two numbers: duration and bounce. Bounce range is -1 to 1. Default (no bounce specified) is 0. About 0.15 "doesn't feel very bouncy", 0.3 is noticeable, and "be cautious about values higher than around 0.4" for UI. Presets are smooth (bounce 0), snappy (small bounce), bouncy (larger). Example from the talk: `.spring(duration: 0.6, bounce: 0.2)`. [P]
- Games: "consistent frame rate of 30 to 60 fps." [P]

### 1.6 Nielsen Norman Group (research-based) [P]
Source: https://www.nngroup.com/articles/animation-duration/
- Most animation 100-500 ms. Feedback (toggle, checkbox) about 100 ms. Modal or large change 200-300 ms. 500 ms "starts to feel like a real drag."
- "It is far more common for animations to be too long than too short."
- Entering takes slightly longer than exiting: popup 300 ms in, 200-250 ms out.
- Use ease-out for entrances ("allows the eye time to focus on the element as it comes to rest"). Ease-in for exits. Linear "looks weird and unnatural."
- Animated motion captures visual attention (Pratt et al. 2010, Psychological Science), which is why simultaneous movers compete.

### 1.7 Not retrieved
- Shopify Polaris motion page returned 404; the tokens file was not found. No Polaris numbers recorded.
- Uber and Airbnb Lottie design guidance: not retrieved as a primary page. Lottie performance guidance seen only on third-party blogs. Nothing recorded.

### 1.8 Cross-verified conclusions (what every system agrees on) [X2]
1. Entrances decelerate (ease-out). Exits accelerate (ease-in). Linear only for constant-rate things (rotation, progress, marquee). Sources: NNg, M3, Carbon, Fluent, Atlassian.
2. Exit is 20-40% shorter than entrance (M3 400 vs 200; M2 250/200 and 300/250; NNg 300 vs 200-250).
3. Duration grows with distance or size (NNg, M2/M3, Carbon, Fluent, Atlassian).
4. Hover and press feedback is 50-150 ms; ordinary transitions 200-400 ms; hero moves 400-600 ms.
5. Spring overshoot is for spatial properties only and is small (Apple bounce <= 0.4; M3 effects never overshoot).

### 1.9 Studio mapping for video (non-interactive) [D/C]
Nobody is waiting on a click in a rendered video, so the upper half of the UI range is legal. M3 explicitly allows 700-1000 ms for non-interactive ambient transitions. Defaults at 30 fps:

| Role | Easing | ms | Frames @30 |
|---|---|---|---|
| Micro (icon, chip, underline) | standard-decelerate `(0,0,0,1)` | 200 | 6 |
| Standard element enter | emphasized-decelerate `(0.05,0.7,0.1,1)` | 400-500 | 12-15 |
| Hero / title enter | emphasized-decelerate | 600-800 | 18-24 |
| Exit | emphasized-accelerate `(0.3,0,0.8,0.15)` | 200-250 | 6-8 |
| Reposition (stays on screen) | emphasized or `(0.4,0,0,1)` | 400-500 | 12-15 |
| Ambient drift / camera push | `(0.4,0,0.2,1)` or linear-ish | 700-1000+ | 21-30+ |

ms to frames:

| ms | 24 fps | 30 fps | 60 fps |
|---|---|---|---|
| 100 | 2.4 | 3 | 6 |
| 200 | 4.8 | 6 | 12 |
| 300 | 7.2 | 9 | 18 |
| 400 | 9.6 | 12 | 24 |
| 500 | 12 | 15 | 30 |
| 700 | 16.8 | 21 | 42 |
| 1000 | 24 | 30 | 60 |

Always round durations to whole frames. A 150 ms token at 30 fps is 4.5 frames; use 4 or 5.

### 1.10 Bezier to After Effects / Remotion maths [D]
For `cubic-bezier(x1,y1,x2,y2)`:
- AE outgoing influence = `x1 * 100` %. AE incoming influence = `(1 - x2) * 100` %. Check against Carbon: standard productive (0.2, 0, 0.38, 0.9) gives out 20%, in 62%. Matches Carbon's published values.
- Start speed multiple of the average speed = `y1 / x1`. End speed multiple = `(1 - y2) / (1 - x2)`. Example: emphasized-decelerate (0.05,0.7,0.1,1) starts at 14x average speed and ends at 0. That is why it feels like a "snap then glide."
- Remotion: `Easing.bezier(x1,y1,x2,y2)` takes the same four numbers.

---

## 2. Animation principles applied to motion graphics

Foundation: Thomas and Johnston, The Illusion of Life (1981). Overview: https://en.wikipedia.org/wiki/Twelve_basic_principles_of_animation [P for definitions].

### 2.1 Ranked importance for MG [S, but widely echoed]
Easing first, then anticipation, then follow-through. https://motioncircles.com/knowledge/the-12-principles-of-animation-applied-to-motion-design/ [S]. Everything else is a refinement.

### 2.2 Slow in / slow out (easing)
- Never leave keyframes linear (see section 1). Wikipedia: more drawings near the start and end of an action. [P]
- Graph editor: use the **speed graph** to shape feel (peak height, tail length, overshoots) and the **value graph** to hit exact values or fix arcs. [S x2] https://olafmotion.com/motion-knowledge/speed-graph-vs-value-graph-after-effects/ and https://motioncircles.com/knowledge/after-effects-graph-editor-tutorial-custom-easing-curves/
- Default Easy Ease (F9) is a starting point only. Using it on everything makes every element feel identical regardless of weight or role. [S] (olafmotion). Vary curves by role: hero gets a tall speed peak and a long flat tail; secondary items get gentler curves.
- Pull the incoming handle long and flat for a gentle stop; one community source says about 75-85% incoming influence. [S]
- Separate dimensions on Position to control X and Y independently, needed for arcs and overshoot. [S]
- Check the speed graph for unplanned spikes or reversals. [S]

### 2.3 Anticipation
- A small reverse move before the main move, so the audience reads intent. [P] Wikipedia.
- Numbers (no citable source): anticipation distance 5-15% of the main travel, 3-6 frames at 30 fps, then the main move. Skip it for UI-style fast moves under 200 ms. [C]

### 2.4 Follow-through and overlapping action
- Wikipedia: parts keep moving after the body stops; different parts move at different rates. [P]
- Implementation: offset child layers or letters by 2-4 frames per level in the hierarchy, with the child's ease settling 3-6 frames after its parent. [C]
- Stagger offsets (cross-verified [X2], three UI-motion blogs agree): 20-50 ms per item for list items, 50-100 ms between distinct sections; cap total stagger at about 300 ms of added delay, total sequence under about 500 ms, and stagger at most 5-8 items (https://movin.design/blog/staggering-lists-without-making-them-slow/, https://designhubs.dev/motion/mo06-delay-and-stagger/).
- Video differs: one vendor measures video cards at 3-6 frames (100-200 ms at 30 fps) per item, formula `delay = index * 4`. [S] https://animatiq.ai/glossary/staggering . Per-character type reveals use 50-100 ms per letter. [S] https://trydemotion.com/blog/kinetic-typography-masterclass
- Studio rule [D/C]: dense UI-like lists use 1-2 frames (33-67 ms); cards and bullets use 3-6 frames; letters 2-3 frames; never exceed 8 staggered items; total cascade <= 24 frames (0.8 s). Direction must follow reading order.

### 2.5 Arcs
- Natural movement follows curved paths; mechanical movement is the exception and may be straight. Fast objects have flatter arcs. [P] Wikipedia.
- Rule: travel between two points on a diagonal gets a bezier motion path or separated X and Y easing so the path curves slightly (a 5-10% sideways bow is a convention [C]). Pure horizontal or vertical UI moves stay straight.

### 2.6 Squash and stretch limits
- Preserve volume: stretch along the motion axis while narrowing the perpendicular axis. [P] (Wikipedia; Josh Comeau on UI icons keeps it subtle and short-lived, snapping back almost immediately and using springs). https://www.joshwcomeau.com/animation/squash-and-stretch/
- Numeric limits [C]: UI and logo work 3-8% deformation; playful 10-20%; above that reads cartoon. Overshoot on scale: one vendor says go to about 110% then settle [S] (motioncircles); another says a spring should overshoot by about 4% with at most one visible oscillation for commercial / B2B [S] (https://animatiq.ai/glossary/spring-physics). Apple says bounce above 0.4 is "too exaggerated for a UI element." [P] Use 4-8% overshoot as the default; 10% max for brand-playful.
- Spring tuning (Remotion-style) [S]: balanced UI `{damping 14, stiffness 180, mass 0.8}`; playful `{damping 10, stiffness 220, mass 0.6}`; damping under 8 wobbles like jelly; over 20 never overshoots.

### 2.7 Timing and spacing (weight)
- Same arc, closer spacing reads light; wider spacing reads heavy. [S] trydemotion. Fast = light and energetic, slow = heavy and dramatic: 10 frames vs 30 frames for the same move "completely changes the feel." [S] motioncircles.
- Vendor frame budgets at 30 fps [S] (https://animatiq.ai/glossary/timing-and-spacing, /easing): fast gesture 8-15 frames, standard reveal 18-24, major scene transition 30-45; entrance 12-24, exit 8-15. These sit above the M3 UI numbers (12-15 frames for 400-500 ms), which is consistent because video has no interaction latency.

### 2.8 Holds
- A hold is a pose that stays still. Rule: the final resolved frame of a logo or title holds motionless at least 15 frames (0.5 s at 30 fps). [S] https://animatiq.ai/glossary/logo-sting
- Dwell on a title card: enough time to read the copy aloud 1.5 times. [S] https://animatiq.ai/glossary/title-card
- Rest beats between busy beats: alternate high-velocity and calm; uniform timing (every card 60 frames) "becomes hypnotic." [S] https://animatiq.ai/glossary/timing-and-spacing
- Use a "moving hold": 1-3% scale drift or 5-10 px translate over the whole hold so frozen frames do not look dead. [C]

### 2.9 Motion hierarchy and "one thing moves at a time"
- Material (primary): "Don't animate multiple elements simultaneously in relation to each other. Individual movements of the elements compete for attention and divide focus." Group related elements and move them as one unit; use one persistent focal element to carry continuity. https://m2.material.io/design/motion/choreography.html [P]
- Moving things capture attention more than static ones (Pratt et al. 2010, cited by NNg). [P]
- Sequencing categories: outgoing, incoming, persistent. Order matters more than speed. [P]
- Primary / secondary / tertiary [C]: primary = the one thing the viewer must learn this beat (exactly one mover at full amplitude and contrast); secondary = supports it (50% amplitude, starts 3-6 frames later or finishes earlier); tertiary = ambient (background drift under 2% of frame per second, low contrast). Secondary action "adds richness without distracting." (motioncircles [S], Wikipedia [P] secondary action).
- Cross-fade warning: two semi-transparent layers overlapping produce "messy and distracting frames." Prefer fade-through: outgoing fades out by peak velocity, then incoming fades in. [P] https://m2.material.io/design/motion/choreography.html

---

## 3. Kinetic typography and on-screen text

### 3.1 Reading speed and duration
| Rule | Number | Source |
|---|---|---|
| Subtitle reading target | 160-180 wpm = 0.33-0.375 s per word | BBC https://www.bbc.co.uk/accessibility/forproducts/guides/subtitles/ [P] |
| Minimum on-screen time | about 0.3 s per word (4 words = 1.2 s) | BBC [P] |
| Add time for labels / names | +1 s | BBC [P] |
| Add time for graphics-heavy shots, figures like 12,353, unfamiliar words, shot changes | "more generous" | BBC [P] |
| Max chars per second, adult | 20 cps; children 17 cps | Netflix https://partnerhelp.netflixstudios.com/hc/en-us/articles/217350977-English-Timed-Text-Style-Guide [P] |
| Min / max duration of one subtitle event | 5/6 s (20 frames at 24 fps) min; 7 s max | Netflix general requirements https://partnerhelp.netflixstudios.com/hc/en-us/articles/215758617 [P] |
| Characters per line / lines | 42 chars (Netflix), 37 chars (BBC/Teletext); max 2 lines landscape, 3 lines for 9:16 (BBC); 9:16 holds about 25 chars in a 90% width region | Netflix, BBC [P] |
| Audio sync | Subtitle should not appear more than 1.5 s before speech nor hang more than 1.5 s after; never more than 2 s late | BBC [P] |
| Gap between subtitles if pause | at least 1 s, ideally 1.5 s | BBC [P] |

Derived: Netflix 20 cps is about 3.5 words per second (about 210 wpm, assuming 5.7 chars per word including space). BBC's 2.7-3.0 wps is the comfortable target; Netflix's is the ceiling. [D]

Studio rules [D]:
- Minimum dwell for any text = `max(1.0 s, 0.3 s x words)` plus 0.5 s if it appears during a transition (frames are lost to the move). Prefer `0.4 s x words` for explainers.
- Numbers, prices, dates, codes: 0.6 s per token minimum. [C]
- Word-by-word captions: each word's *entrance animation* lasts 120-250 ms [S] https://animatiq.ai/glossary/word-level-captions , but dwell follows speech (about 0.4 s per word at 150 wpm speech). Lines of 3-5 words max for phones. [S]
- One idea per card. Narration carries the sentence; the card carries the number or keyword (redundancy and signaling effects, Mayer and Moreno 2003, cited by https://onecraft.app/blog/on-screen-text-best-practices-video/ [S]).
- Lower third: enter 15-20 frames, hold 90-150 frames (3-5 s), exit 15 frames. [S] https://animatiq.ai/glossary/lower-third
- Title card: 45-90 frames dwell (1.5-3 s). Title at least 2.5x the kicker size. [S] https://animatiq.ai/glossary/title-card

### 3.2 Safe areas (broadcast and web video)
- EBU R95: action safe = central 93% (3.5% inset per edge); graphics safe = central 90% (5% inset). At 1920x1080: action 1786x1004 (inset 67/38 px), graphics 1728x972 (inset 96/54 px). [P/X2] https://tech.ebu.ch/publications/r095 and https://winberg.ie/tools/safe-areas/
- DPP/BBC caption cage: 80% width x 90% height for 16:9 (65% x 90% for 4:3). BBC online: subtitles inside the central 90% vertically and 75% horizontally for 16:9; reversed for 9:16 (75% vertical, 90% horizontal). [P] BBC guidelines.
- At 3840x2160 the graphics-safe inset is 192 x 108 px. [D]
- Default for web / YouTube 16:9 delivery: 5% margin (96 x 54 at 1080p) for all text. [D]

### 3.3 Safe zones for 9:16 (1080 x 1920)
| Platform | Top | Bottom | Sides | Status |
|---|---|---|---|---|
| Instagram / Facebook Reels (Meta ads guide) | 14% = 269 px | 35% = 672 px (Stories: 20% = 384 px) | 6% = 65 px | Percentages stated by Meta; pixels are derived. Multiple secondaries agree [X2]: https://shino.app/blog/tiktok-reels-safe-zones , https://blog.adnabu.com/meta-ads/meta-safe-zones/ |
| TikTok | about 150-240 px | about 450-660 px | left 60-120, right 120-200 (button column) | No fixed official number; TikTok says it depends on caption length. Sources disagree, so use the strictest. [S/X2] |
| YouTube Shorts | about 288 px | about 672 px | left 48, right 192 | YouTube publishes no pixel numbers. Values are community readings. [S] https://www.usekeymo.com/specs/youtube-shorts-safe-zone and https://clipzi.app/en/blog/shorts-tiktok-reels-safe-zones |

**Studio universal box [D]:** top 290, bottom 680, left 120, right 200. Safe rectangle x 120-880, y 290-1240 (760 x 950 px). Meta-only box is wider (x 65-1015, y 269-1248). Centered, short lines survive both. Captions sit around y 1000-1250 (chest height); hook titles around y 280-500. [S] shino.app. Logos: top-left or top-center, never bottom-right. Treat all numbers as margins, since apps redesign often.

### 3.4 Type sizes
- BBC authoring rule: line box 7-8% of frame height for 16:9 (76-86 px at 1080p; 151-173 px at 2160p); 3.9-4.5% of frame height for 9:16 (75-86 px at 1920). Both land at about 76-86 px at 1080 wide. [P] BBC guidelines section 9.2.1; derivation also in https://onecraft.app/blog/on-screen-text-best-practices-video/
- Players may scale authored size by 0.6-0.8 on most screens; small phones keep 1.0. [P] BBC
- Apple tvOS (1920x1080 point canvas): default 29 pt, minimum 23 pt (2.1% of height). iOS 17 pt default, 11 pt minimum. [P] https://developer.apple.com/design/human-interface-guidelines/typography
- Studio floor [D]: text that must be read in motion >= 4% of frame height (43 px at 1080p, 86 px at 2160p); fine print never below 2.1% (23 px at 1080p, 46 px at 4K); captions as BBC line box. To go from 1080p to 4K, multiply every px value by 2 (design in a 1920x1080 coordinate system and scale the composition).
- Hierarchy: headline : body ratio at least 2.5:1 [S]; two typefaces maximum (one display, one text) and two to three weights [C].
- Line spacing: body 120-145% of size [P] Butterick https://practicaltypography.com/line-spacing.html . Multi-line display type is set tighter, about 100-115% [C].
- Tracking: large display type tightened slightly, small caps or labels opened up [C]. Calm title cards can expand tracking slowly over 60 frames (a 1-3% total change) [S] https://animatiq.ai/glossary/title-card
- Avoid decorative faces for body; bold sans (Inter, Helvetica Neue, SF Pro) stay legible in motion. [S] trydemotion

### 3.5 Contrast on video
- WCAG 2.2 SC 1.4.3: 4.5:1 for normal text, 3:1 for large (18 pt, or 14 pt bold). Applies to "images of text", which includes burned-in video text. https://www.w3.org/WAI/WCAG22/Understanding/contrast-minimum.html [P]
- Check the worst frame of each scene, not the first. Use a scrim, panel or solid band under text over photos. [S] onecraft. Place text on a dark container for variable footage. [S]

### 3.6 Kinetic-type behaviours
- Keep a fixed reading anchor; do not make the eye jump across corners. Match curve to phonetics: plosives snap, vowels ease. [S] https://animatiq.ai/glossary/kinetic-typography
- Word entry 15-30 frames, easing `(0.05,0.9,0.1,1.0)`. Vary timing between words; identical 15-frame entry on every word "reads like a mechanical preset." [S]
- Emphasis words get more time; supporting words move faster. [S] trydemotion
- Kinetic slam: enter at 1.15-1.3x scale, settle to 1.0 in 4-6 frames. Reserve for key nouns and verbs; if every word slams, hierarchy collapses. [S] https://animatiq.ai/glossary/word-level-captions
- Keep rotation / 3D tumble minimal; legibility in the first 2-3 frames of each word comes first. [S]

---

## 4. Pacing and editing for explainers, promos and social

### 4.1 Shot length and cut rate
- Hollywood average shot length fell from about 12 s (1950s) to a bit under 4 s (2000s). [P-ish: Cutting et al. 2011, quoted in a PDF snippet; full paper not opened] https://www.researchgate.net/profile/James-Cutting/publication/283327317_Shot_Durations_Shot_Classes_and_the_Increased_Pace_of_Popular_Movies
- 8,770 features 1930-2025: median 2017-2025 film has 1,535 shots, about one shot every 4 s. Director explains 70% of variance in pace. [P] https://stephenfollows.com/p/how-many-shots-are-in-the-average
- YouTube documentary sample (4 videos, 1 author): 2 to 15 picture changes per minute (median shot 4.1-5.0 s on the fast channels; 29.4 s on the slow one). Opening minute about 19 changes per minute on the fastest channel. Dissolves about 0.75 s, dips about 0.8 s. [S] https://umbrellacreators.com/blog/youtube-video-cut-pacing-data
- Short-form cut intervals (secondary aggregator) [S]: educational Reels 2.5-4 s; YouTube Shorts explainers 3-5 s; high-energy 1-2 s alternated with 4-6 s for emotional or complex beats; add 0.5-1 s when reframing 16:9 to 9:16. https://reelmind.ai/blogs/typical-video-transition-duration-guide-for-pacing-and-cuts
- **Studio defaults [D/C]:** explainer (16:9) one visual change every 2.5-4 s (15-24 changes per minute counting graphic builds, hard cuts maybe half of that); promo 1.5-2.5 s; social 9:16 explainer 2.5-4 s; never the same shot length three times in a row (vary +/- 25%). Change the picture at least every 6 s; a hold longer than 8 s needs internal motion.

### 4.2 Total length
- Explainer ideal 60-90 s. Dataset of 161 SaaS videos from one vendor: median 60 s, 83% under 90 s, 4% over 120 s. Ads and app stores 15-30 s. [S, vendor data] https://motiongraphix.io/explainer-video-length/
- Reels ads 15-30 s perform best. [S, secondary] https://adlibrary.com/posts/meta-reels-ads-guide-2026

### 4.3 Hook and intro length
- Measured sample of 25 large YouTube channels / 50 videos (single author): voice starts in the first second in 43 of 50 videos (median 0.08 s); 49 within 5 s. 35 of 50 have a pause of 3 s or more, so silence is allowed. [S] https://umbrellacreators.com/blog/the-30-second-rule-engineering-youtube-hooks
- YouTube's own "Intro" key moment is retention at 30 s; it publishes no target percentage. [P via that page citing YouTube Help https://support.google.com/youtube/answer/9314415]
- Deliver the core premise by seconds 3-5 for 20-60 s educational clips. [S, secondary]
- Official Meta / TikTok "first 3 seconds" guidance could not be retrieved; treat "hook in 1-3 s" as industry convention, not a verified spec.
- **Studio rule [C/D]:** first meaningful motion on frame 0-6, first claim visible by 1.0 s (30 frames), no logo sting before the hook on social; logo sting goes at the end or after the hook. A full-screen logo intro longer than 2 s only for broadcast / long-form.

### 4.4 Logo and sting lengths (sources conflict, so flagged)
| Claim | Source |
|---|---|
| Visual sting 1.5-3.0 s (45-90 frames at 30 fps), resolve within 60-90 frames, final frame holds at least 15 frames; intros longer than 3 s lose viewers on social | https://animatiq.ai/glossary/logo-sting [S] |
| "Generally 3 to 7 seconds" for logo animation | https://www.designbolts.com/2023/06/15/how-long-should-a-logo-animation-be-9-perfect-examples/ [S, snippet only] |
| Sonic logo (audio) typically 1-3 s | https://soundout.com/learn/what-is-a-sonic-logo [S]; another says 3-5 s https://creativeadslab.com/sonic-branding-2026-strategy-for-audio-ad-success/ [S] |

Studio decision [D/C]: opening sting 1.5-3 s (45-90f @30) total, including a 0.5 s hold; end-card / outro 3-5 s with CTA; audio sting 1-3 s ending on the hold frame. Sources disagree at the upper end, so the shorter number is chosen for social.

### 4.5 Cutting priorities (Murch)
Walter Murch's Rule of Six, weights for choosing a cut: emotion 51%, story 23%, rhythm 10%, eye-trace 7%, 2D screen plane 5%, 3D space 4%. [X2] https://artlist.io/blog/eye-trace-and-rule-of-six-editing/ and https://www.studiobinder.com/blog/walter-murch-rule-of-six/ . Use as tiebreaker: never trade emotion or story for a prettier beat match.

### 4.6 Cut on beat: BPM to frames
Formula [D]: `frames_per_beat = fps * 60 / BPM`. Beat n lands at `frame = round(n * fps * 60 / BPM)`. Compute from the beat index each time, never by repeatedly adding a rounded number, otherwise drift accumulates.

| BPM | 24 fps | 25 fps | 30 fps | 60 fps |
|---|---|---|---|---|
| 90 | 16.00 | 16.67 | 20.00 | 40.00 |
| 100 | 14.40 | 15.00 | 18.00 | 36.00 |
| 120 | 12.00 | 12.50 | 15.00 | 30.00 |
| 128 | 11.25 | 11.72 | 14.06 | 28.13 |
| 140 | 10.29 | 10.71 | 12.86 | 25.71 |
| 150 | 9.60 | 10.00 | 12.00 | 24.00 |

Integer-friendly pairs: 30 fps with 60, 75, 90, 100, 120, 150 BPM; 24 fps with 60, 80, 90, 96, 120, 144, 160; 25 fps with 75, 100, 125, 150. One bar (4 beats) at 120 BPM = 2.0 s = 60 frames at 30 fps.
Rounding a beat to the nearest frame is at most half a frame off (16.7 ms at 30 fps), well inside the audio sync tolerance below. NTSC 29.97 vs 30 drifts about 1.8 frames per minute; render at the exact project fps. [D]

Rules [C unless noted]:
- Hard cuts and big reveals land on downbeats (beat 1 of the bar). Smaller elements land on beats or half-beats. Transitions end on the beat, so the new scene starts on it.
- Cut every 1, 2 or 4 beats; use odd counts (3 or 5 beats) only for a deliberate break.
- Whip transitions: peak velocity on the beat, hand off on the downbeat. [S] https://animatiq.ai/glossary/video-transition
- Three-beat cadence: beat 1 anticipation, beat 2 action, beat 3 settle. [S] https://animatiq.ai/glossary/timing-and-spacing

### 4.7 Matching motion to sound
- Perception limits (ITU-R BT.1359): audio leading video is detectable beyond about 45 ms; audio lagging beyond about 125 ms; acceptability to +90 / -185 ms. [X2, secondary: 5G-MAG doc quoting the ITU text, plus a second summary] https://www.5g-mag.com/docs/Time_synchronization_services_for_media_production_over_5G_networks.pdf
- Derived: at 30 fps sound may be at most 1 frame early and up to 3 frames late relative to the visual hit; the target is frame-exact. At 24 fps 45 ms is 1.1 frames. [D]
- Every visual impact (slam, snap, wipe peak) gets a sound on the same frame. Long moves get a rising swell that ends on the impact. [C]
- A transition feels disjointed if audio cuts abruptly while the picture morphs; overlap audio across the seam (J-cut / L-cut). [S] animatiq video-transition and reelmind
- Loudness reference from the measured YouTube sample: about -13.7 to -15.8 LUFS integrated (single author) [S].

---

## 5. Composition and color in motion

### 5.1 Composition
- Grid: design on a 12-column grid at 1920x1080 with margins at the graphics-safe inset (96 x 54 px) and an 8 px base unit [C]. Gutter 24 px [C].
- One focal point per beat; focal element sits on a third line or the optical center, with at least 40% of the frame left as negative space for hero titles [C].
- Staging (principle 3): contrast, isolation and depth of field direct the eye. [P] Wikipedia / trydemotion.
- Match-cut alignment must be pixel-exact (10 px off reads as a glitch). [S] https://animatiq.ai/glossary/match-cut

### 5.2 Color
- 60-30-10: 60% dominant (usually the background), 30% secondary, 10% accent. Interior-design heritage; widely repeated, not a standard. [S/X2] https://www.colorpickerweb.com/60-30-10-color-rule/ , https://madegooddesigns.com/60-30-10-color-rule/ . Use 1 accent hue for calls to action and the single focal element.
- Limited palette [C]: max 5 hues per scene (2 neutrals + 1 brand + 1 accent + 1 semantic). Accent never used for body text.
- Contrast: text 4.5:1, large text and meaningful graphics 3:1 (WCAG). [P]
- Dark backgrounds: Material recommends dark grey `#121212` rather than pure black; white body text on it reaches 15.8:1; desaturate accents so they still reach 4.5:1; lighter surfaces for higher elevation. [P] https://m2.material.io/design/color/dark-theme.html
- Light backgrounds: use off-white (for example `#F7F7F5` rather than `#FFFFFF`) and near-black text (`#111`), reserve pure white for highlights [C].
- Saturated accent on dark can bloom; keep peak chroma accents to under 10% of pixels [C, follows 60-30-10].
- Never glow-for-glow's-sake, generic neon gradients, or random particles (see rules/ban-list.md).

### 5.3 Motion blur and shutter angle
- 180 degree shutter: exposure = `1 / (2 * fps)`. 1/48 s at 24 fps, 1/60 at 30, 1/120 at 60. [X2] https://expertphotography.com/photography-180-degree-rule , https://www.captureguide.com/180-degree-shutter-rule/
- After Effects defaults: shutter angle 180, shutter phase -90 (blur centered on the frame). [X2, Adobe community answers] https://community.adobe.com/questions-529/final-frame-in-animation-still-has-motion-blur-60182 . Set phase to 0 if blur must stop exactly on the last keyframe. Keep 180 at all frame rates for a natural look; 60 fps content has half the absolute blur time but the same ratio.
- Apply blur only above a velocity threshold (a whip pan, a slam), scaling blur radius with instantaneous speed, for example `min(20, |v| * 0.5)` px. [S] https://animatiq.ai/glossary/motion-blur . Static or slow elements stay sharp. Stylized 2D/UI-flat work may use 90-180 degrees.
- In code renders: use sub-frame sampling (5-16 samples across the shutter interval) rather than a CSS blur filter whenever the result is a hero move. [C]

### 5.4 Frame rates
| fps | Use | Source |
|---|---|---|
| 24 | Cinematic / film-look, narrative, brand films. Chosen for sound film in 1926 as a compromise between 22-26 fps theatrical practice | https://en.wikipedia.org/wiki/Frame_rate [P] |
| 25 / 50 | PAL regions broadcast | Wikipedia [P] |
| 30 (29.97) / 60 (59.94) | Web, social, UI demos, screen recordings; NTSC lineage | Wikipedia [P]; vendor suggests 30 for social, 60 for UI demos [S] https://animatiq.ai/glossary/frame-rate-timebase |
| 60 | Fluid UI micro-interaction demos, game capture | [S] |
| 12 drawings per second ("on twos" at 24) | Stylized hand-drawn look; "on the edge of being objectionably jerky" for fast motion | Wikipedia [P] |

YouTube accepts 24, 25, 30, 48, 50, 60 and wants upload to match the native frame rate. Recommended 1080p SDR bitrate: 8 Mbps at 24-30 fps, 12 Mbps at 48-60 fps; 2160p SDR 35-45 / 53-68 Mbps. [P] https://support.google.com/youtube/answer/1722171

**Studio default [D]:** 30 fps for explainers and social (matches tokens in this file); 24 fps for cinematic brand pieces; 60 fps only if the content is UI that must feel fluid and the platform will not recompress it below 60. Pick the fps first, then the BPM or retime the music so beats land on whole frames.

---

## 6. Transitions taxonomy

Principle: the straight cut is the default and is "cognitively invisible." Any other transition draws attention to the seam, so it must say something. Keep plain cuts for the large majority of edits (one vendor says about 80%) [S] https://animatiq.ai/glossary/video-transition . Also keep directional continuity: if shot A exits right, shot B enters from the right. [S]

| Type | Use when | Typical length | Notes |
|---|---|---|---|
| Hard cut | Default; same idea continues; on a beat or on action | 0 frames | Cut on movement, on a downbeat, or on a word. |
| Match cut | Two shots share a shape, position, color or trajectory and you want to assert a connection | Cut itself; design the end pose of A and start pose of B to be identical at the seam | Align bounding boxes to the pixel; build backward from the seam. StudioBinder: https://www.studiobinder.com/blog/match-cuts-creative-transitions-examples/ [P]; frame-tolerance 1-6 frames [S] animatiq |
| Dissolve | Passage of time or place, softer mood | Film: 24-48 frames (1-2 s) [P] https://www.studiobinder.com/blog/types-of-editing-transitions-in-film/ ; MG: 12-24 frames at 30 fps (0.4-0.8 s) [S] animatiq ; measured documentary dissolves about 0.75 s [S] | Avoid for energetic promos. Prefer fade-through over cross-fade for UI layers (no half-transparent overlap). |
| Fade to / from black | End of act or video, start of film; signals "ending" | 24-48 frames | StudioBinder warns audiences may think the story is over. [P] |
| Wipe / slide / push | Spatial relationship, next step in a sequence, before/after | 12-20 frames (0.4-0.67 s) at 30 fps | Use `emphasized` easing; wipe edge direction follows reading or flow direction. |
| Iris / shape reveal | Focus on one element, logo reveals | 15-24 frames | Center on the next scene's focal point. |
| Shape morph (path or container transform) | One persistent object becomes the next scene's container: card to page, icon to chart | 300-500 ms (9-15 frames) for container transform; 18-30 frames for hero morph | Material container transform: the container carries continuity; content inside fades through. Keep one focal element persistent. [P] https://m2.material.io/design/motion/the-motion-system.html |
| Whip pan / swipe | Energy, quick topic change, travel; only with real motion energy | 6-12 frames, with the seam on the peak-velocity frame | Heavy directional blur at peak, hand off on a downbeat, match velocity between shots. [S] animatiq |
| Fade-through | Replace content in a container without ugly overlap | 90 ms out then 210 ms in is the Material figure from memory, unverified here | Outgoing finishes fading at peak velocity, then incoming fades in. [P for behavior] M2 choreography |
| Zoom / scale through | Enter a detail or exit to overview | 18-30 frames | Pair with a 5-10% overshoot only on entry. [C] |
| Flash / glitch | Impact or beat hit only | 2-4 frames | Overuse reads as slop. |
| J-cut / L-cut (audio lead or tail) | Smooth dialog or voiceover between scenes | Audio leads or trails by 6-15 frames | [S] reelmind |

Rules [S unless marked]:
- A transition consumes frames from both scenes: a 20-frame transition overlaps 10 frames of A with 10 frames of B. Budget the overlap so neither scene's text is covered during its read time. (animatiq)
- Over-transitioning "exhausts the viewer"; one signature transition per video plus cuts is better than six different ones. [C]
- The shot before a transition must hold its content for its full read time before the seam starts. [D]

---

## 7. Cheat sheet

### 7.1 Easing tokens
| Name | cubic-bezier | Use |
|---|---|---|
| ease-enter (M3 emphasized-decelerate) | `0.05, 0.7, 0.1, 1.0` | Main entrances |
| ease-exit (M3 emphasized-accelerate) | `0.3, 0.0, 0.8, 0.15` | Permanent exits |
| ease-move (Atlassian ease-in-out bold) | `0.4, 0.0, 0.0, 1.0` | Reposition, scale on screen |
| ease-standard (M3 standard) | `0.2, 0.0, 0.0, 1.0` | Small utility |
| ease-std-decel / accel (M3) | `0,0,0,1` / `0.3,0,1,1` | Small enters / exits |
| ease-micro (Atlassian ease-out practical) | `0.4, 1, 0.6, 1` | Hover, fades |
| Carbon productive standard | `0.2, 0, 0.38, 0.9` | Quiet data motion |
| Carbon expressive standard | `0.4, 0.14, 0.3, 1` | Showpiece moves |
| Carbon exit productive / expressive | `0.2,0,1,0.9` / `0.4,0.14,1,1` | Exits |
| Fluent decelerate-mid / accelerate-mid | `0,0,0,1` / `1,0,1,1` | General |
| Heavy ease-out (vendor "expo") | `0.16, 1, 0.3, 1` | Slams, lower thirds [S] |
| Linear | `0,0,1,1` | Rotation, progress, marquee only |
| Spring balanced / playful | damping 14, stiffness 180, mass 0.8 / damping 10, stiffness 220, mass 0.6 | Overshoot 4% max [S] |

### 7.2 Durations
| Role | ms | Frames @30 |
|---|---|---|
| Hover / press | 50-150 | 2-4 |
| Small element in/out | 200 | 6 |
| Standard enter | 400-500 | 12-15 |
| Exit | 200-250 | 6-8 |
| Hero / large move | 500-800 | 15-24 |
| Ambient (no input) | 700-1000+ | 21-30+ |
| Stagger step (video cards) | 100-200 | 3-6 |
| Stagger step (dense UI list) | 33-67 | 1-2 |
| Scene transition | 400-800 | 12-24 |
| Whip | 200-400 | 6-12 |
| NNg upper bound for UI | 500 | 15 |

### 7.3 Reading and text
| Item | Value |
|---|---|
| Reading target | 160-180 wpm (BBC) = 0.33-0.375 s/word |
| Min per word | 0.3 s; min event 1.0 s (Netflix 5/6 s); max 7 s |
| Netflix limit | 20 cps adult, 17 cps children, 42 chars/line, 2 lines |
| BBC | 37 chars/line; 3 lines and 25 chars at 90% width for 9:16 |
| Label extra time | +1 s |
| Line box | 7-8% of height (16:9), 3.9-4.5% (9:16) = 76-86 px |
| Min readable | 4% of height (43 px @1080, 86 px @4K); absolute floor 2.1% (Apple tvOS 23 pt) |
| Contrast | 4.5:1 text, 3:1 large / graphics |
| Body line spacing | 120-145% |
| Lower third | in 15-20f, hold 90-150f, out 15f |
| Title card | 45-90f dwell |

### 7.4 Safe zones
| Target | Margins |
|---|---|
| Broadcast 16:9 graphics-safe | 5% (96 x 54 px @1080p; 192 x 108 @4K) |
| Broadcast action-safe | 3.5% (67 x 38 px @1080p) |
| 9:16 Meta Reels | top 269, bottom 672, sides 65 px |
| 9:16 universal studio box | top 290, bottom 680, left 120, right 200 -> x 120-880, y 290-1240 |
| Captions 9:16 | y about 1000-1250 |
| Hook title 9:16 | y about 280-500 |

### 7.5 Frame rates and motion blur
| Item | Value |
|---|---|
| Default | 30 fps (social, explainer); 24 fps cinematic; 60 fps UI only |
| Shutter | 180 degrees = 1/(2 fps); AE phase -90 |
| BPM -> frames | `fps * 60 / BPM`; use `round(n * fps * 60 / BPM)` |
| A/V sync | audio <= 1 frame early, <= 3 frames late @30 fps |

### 7.6 Pacing and length
| Item | Value |
|---|---|
| Explainer total | 60-90 s; ads 15-30 s |
| Cut rhythm | one visual change every 2.5-4 s (explainer); 1.5-2.5 s (promo); vary +/-25% |
| Hook | first motion frame 0-6; first claim by 1.0 s; premise by 3-5 s |
| Logo sting | 1.5-3 s (45-90f) incl. 0.5 s hold; end card 3-5 s |
| Dissolve | 12-24f @30 (MG), 24-48f (film) |
| Murch weights | emotion 51, story 23, rhythm 10, eye-trace 7, 2D 5, 3D 4 |

---

## 8. Flags, conflicts and gaps

**Single-source claims that I used anyway (verify before hard-coding):**
- Frame budgets for kinetic type, lower thirds, logo stings, stagger in frames, spring presets: all from animatiq.ai's glossary (https://animatiq.ai/glossary), a commercial AI-video tool. They are internally consistent and match M3 where overlap exists, but they are vendor heuristics.
- Cut-rate data from umbrellacreators.com (4 videos), hook data (25 channels, 1 author), explainer length (161 SaaS videos, 1 vendor).
- 60-30-10 is interior-design folklore.
- Graph editor tips (influence 75-85%, speed vs value graph) come from two MotionCircles / Olaf pages, not from School of Motion, Jake Bartlett or Ben Marriott.

**Not retrievable in this session:**
- School of Motion pages returned 404; Jake Bartlett and Ben Marriott material is course/video-only. Their specific advice is not recorded.
- Shopify Polaris motion tokens (404). Uber / Airbnb Lottie design guidance (not retrieved as a primary document).
- Official TikTok and YouTube Shorts pixel safe zones do not exist as fixed numbers; Meta's 14/35/6% is repeated by several third parties, but I did not open Meta's own page (it is dynamic).
- ITU-R BT.1359 original text not opened (numbers via two secondary summaries).
- Cutting et al. shot-length study seen only as a search-result snippet.
- Material "fade through" 90 ms / 210 ms numbers are from memory and not verified here.

**Conflicts:**
- TikTok bottom margin ranges 450-670 px across sources; YouTube Shorts left margin 48 vs 65 px; Meta unified 20-35% bottom vs older 250 px top / 320 px bottom figures. Rule: take the strictest.
- Logo duration: 1.5-3 s vs 3-7 s. Shorter chosen for social.
- UI stagger 20-50 ms vs video stagger 100-200 ms: reconciled by context (interactive dense lists vs passive video cards).
- Spring "bounce" ceilings: Apple 0.4 vs vendor 4% overshoot: different units; keep both (bounce <= 0.3, overshoot 4-8%).

**Primary URLs used:**
https://m3.material.io/styles/motion/easing-and-duration/tokens-specs
https://m3.material.io/styles/motion/easing-and-duration/applying-easing-and-duration
https://m3.material.io/styles/motion/overview/specs
https://m2.material.io/design/motion/speed.html
https://m2.material.io/design/motion/choreography.html
https://m2.material.io/design/color/dark-theme.html
https://carbondesignsystem.com/elements/motion/overview/
https://atlassian.design/foundations/motion
https://fluent2.microsoft.design/motion
https://developer.apple.com/design/human-interface-guidelines/motion
https://www.nngroup.com/articles/animation-duration/
https://www.bbc.co.uk/accessibility/forproducts/guides/subtitles/
https://partnerhelp.netflixstudios.com/hc/en-us/articles/217350977-English-Timed-Text-Style-Guide
https://partnerhelp.netflixstudios.com/hc/en-us/articles/215758617
https://tech.ebu.ch/publications/r095
https://www.w3.org/WAI/WCAG22/Understanding/contrast-minimum.html
https://support.google.com/youtube/answer/1722171
https://en.wikipedia.org/wiki/Twelve_basic_principles_of_animation
https://en.wikipedia.org/wiki/Frame_rate
