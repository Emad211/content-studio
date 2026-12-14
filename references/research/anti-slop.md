# Anti-"AI Slop" Ban List for Motion Graphics and Video Editing

Researched 2026-10-27 for claude-motion-studio. Purpose: a definitive, evidence-graded list of the tells that make AI-made or template-made motion graphics look generic, cheap or amateur, plus what professionals do instead, plus a machine-checkable subset Claude can verify in code and rendered frames.

## 0. How to read this report

Confidence tags used on every item:

- [H] three or more independent sources agree
- [M] two sources agree
- [S] single source (treat as a hypothesis, not a law)
- [C] sources conflict (conflict is explained in the item)
- [I] my own inference from the evidence (not stated by any source)
- [UI] derived from UI/web-animation guidance; the principle transfers to video but the exact numbers must be re-scaled

Source codes are listed in Section D. URLs are inline next to each claim.

### Evidence quality warning (read this first)

1. The research ecosystem for this topic is thin on primary professional voices. The web search tools surfaced mostly (a) AI-design-slop articles about websites/UI, (b) SEO-style blog posts about video editing, and (c) GitHub "anti-slop" skills for coding agents. There is very little first-hand writing from senior motion designers (Buck, Gunner, Animade, ordinary folk, Motionographer essays) that the tools could reach. Where I could not find a pro source I say so rather than inventing one.
2. Reddit was blocked (403 through r.jina.ai and the fetchers), X search had no available account, and YouTube auto-subtitle download was rate-limited after four transcripts. So r/MotionDesign, r/editors, r/AfterEffects and X threads are NOT directly quoted; only their titles and snippets appeared in search results.
3. One article was rejected as unreliable: frameandfocal.com "Five Overused Video Effects" (https://frameandfocal.com/photography-glossary/five-overused-video-effects-and-tropes-181231). It cites precise statistics (63% retention drop, "MIT Media Lab", "ARRI White Paper #LFA-2022", "Adobe CC Usage Dashboard") that appear fabricated, i.e. it is itself AI slop. Nothing from it is used here. Treat any similar "precise statistic, no verifiable citation" claim with suspicion.
4. Many video-editing sources are vendor blogs (caption tools, editing agencies, AI clip tools). Their numbers are plausible conventions, not research. They are tagged accordingly.

---

# A. THE BAN LIST

Format per item: ID, the tell, why it reads as slop, what pros do instead (with numbers), sources, confidence.

Conventions: durations are given in seconds with 30 fps frame equivalents. "Entrance/exit" refers to on-screen element motion in video; UI numbers are marked [UI].

## A1. Motion: easing, timing, choreography

### M1. Linear interpolation on anything that is not constant-speed motion [H]
- Why it reads as slop: constant speed is how a machine moves; real objects accelerate and decelerate. In the graph editor a linear move is a hard-edged zigzag "and in real life nothing really moves like this" (MotionXP transcript). AI/code defaults (`interpolate()` without an easing, CSS `linear`) produce it silently.
- Instead: ease-out for arrivals (starts fast, settles), ease-in at about 60-75% of the entrance duration for exits, ease-in-out for on-screen repositioning, linear ONLY for truly constant things (marquee, progress bar, scrubbing, a rotation loop). Use strong custom curves, not the weak built-ins: `cubic-bezier(0.23, 1, 0.32, 1)` for ease-out and `cubic-bezier(0.77, 0, 0.175, 1)` for ease-in-out (Emil Kowalski's standards). In AE the keyframe equivalent is Easy Ease (F9) followed by graph-editor handle edits, not left at the default 33% influence.
- Sources: https://trydemotion.com/blog/mastering-motion-timing ; MotionXP easing transcript (YouTube HpVtzOtaHlg, fetched via yt-dlp subtitles) ; https://olafmotion.com/tips/motion-design-tips-guide/ ("random default linear keyframes with no easing") ; https://github.com/emilkowalski/skills/blob/main/skills/review-animations/STANDARDS.md ; https://github.com/haidrrrry/claude-remotion-skill/blob/main/README.md (rule 1 "never linear interpolation")

### M2. The same easing and the same duration on every element (the "default habit") [M]
- Why: an easing that never varies reads as a tool default, not a decision. A working motion designer described being exposed in an interview: "a lot of the easing looked the same... I had developed a default, a habit without even realizing it" (YouTube YHN_auJU9Rs transcript). The antislop motion rules list "Identical easing/timing on everything - no sense of weight or purpose" as a tell (F-6).
- CONFLICT [C]: other sources say the opposite-sounding thing, that easing should be CONSISTENT for similar elements (Olaf: "different easing curves for similar elements in the same scene" is a mistake). Resolution: use a small named family (2-4 curves) assigned by ROLE (enter, exit, emphasis, camera). Same role = same curve; different role = different curve. One curve for everything = the tell; a different random curve per layer = also the tell.
- Instead: define a motion token table once (e.g. `enter`, `exit`, `settle`, `drift`) with distinct curve + duration scale, and make duration differ by meaning: snappy for confirmation, slower for focus.
- Sources: YHN_auJU9Rs transcript ; https://raw.githubusercontent.com/muris11/anti-ai-slop/main/skills/antislop-motion/SKILL.md ; https://olafmotion.com/tips/motion-design-tips-guide/

### M3. Fade-in on everything / identical reveal for every element [H]
- Why: "Fade-in on every section as the universal scroll effect. This is the #1 motion tell." (antislop-motion F-1). Krebs/Mania describe the failure modes as "either nothing moves, or everything fades in with the same timing." A uniform 0.3 s fade is called out as the standard AI-site motion layer (uimotionprompts). In video the equivalent is every title/card/stat doing opacity 0 to 1 plus a small rise.
- Instead: pick an entrance VOCABULARY of 3-5 moves matched to meaning (mask/line reveal, slide-from-mask, scale-slam for a hero number, wipe, cut-in) and assign by hierarchy; hero element gets the most distinctive entrance, secondary elements the quietest. Kinetic-typography practice: "Every word arrives with a move. Nothing simply fades in." One page/scene = ONE orchestrated entrance, 0.4-0.8 s total including stagger (Hallmark; web-derived).
- CAUTION [I]: the popular Claude Remotion skill prescribes "3-property entrances (fade + rise + scale)" on everything plus staggered everything. If every Claude run uses that, the output converges on one look again. Hallmark's rule is the opposite: "Never a fade, a sweep and a scale on one element." Treat "fade + 8px rise" as ONE motion, not three.
- Sources: antislop-motion (URL above) ; https://www.mania.design/blog/spot-the-slop-a-ui-designers-guide-to-fixing-ai-defaults/ ; https://uimotionprompts.com/blog/how-to-fix-ai-slop-website ; https://raw.githubusercontent.com/PHANTOMTONYT/motion-design-skills/main/kinetic-typography/SKILL.md ; https://raw.githubusercontent.com/nutlope/hallmark/main/skills/hallmark/references/craft.md

### M4. Everything moves at once / no motion hierarchy [H]
- Why: moving draws the eye. A designer's own words: "If you have a small piece of information at the bottom of your hierarchy... as soon as you animate it, it suddenly becomes the most important piece of information at that moment" (Nowack Design transcript). "When everything moves, nothing matters" (antislop-motion). The eye can only follow one thing (kinetic-typography skill).
- Instead: decide the hierarchy first, then animate top-down. "Only one or two elements should have strong motion at any given moment" (Olaf). Static elements stay static. Lead the eye with direction: move toward where the next thing appears (Nowack). Stagger groups at 30-80 ms between items [UI] with total group stagger no more than 0.5 s (kinetic-typography skill); overlap actions (next starts before the previous finishes) rather than lockstep.
- Sources: https://www.youtube.com/watch?v=9DhC0QYij5I (Nowack Design, transcript) ; https://olafmotion.com/tips/motion-design-tips-guide/ ; antislop-motion ; PHANTOMTONYT kinetic-typography SKILL.md ; Emil STANDARDS (stagger)

### M5. Bounce, elastic and overshoot as a default style [M, partly C]
- Why: overshoot on every pop is the AE/CapCut tutorial reflex and now the AI default ("bounce on every hover" is named in the Hallmark pitch). It signals "playful template" regardless of brand.
- Instead: exponential ease-out by default. Overshoot only for small pops on the one hero element and only if the brand is playful. Kinetic-typography skill: "Overshoot (back.out) only for small pops; no elastic or bounce." Emil: spring bounce 0.1-0.3, "avoid bounce in most UI". Hallmark gate 12: no bounce/overshoot easing on UI state. A real weight-bearing use is legitimate: a falling object gets a 1-3 frame overshoot on landing so it "has weight" (MotionXP).
- CONFLICT [C]: Val Head notes bounce/elastic simply needs longer durations (400-500 ms) rather than being banned. Position: not banned, but never the default and never on more than one element class.
- Sources: https://raw.githubusercontent.com/nutlope/hallmark/main/skills/hallmark/references/gates.md (gate 12) ; PHANTOMTONYT SKILL.md ; Emil STANDARDS ; https://valhead.com/2016/05/05/how-fast-should-your-ui-animations-be/ ; MotionXP transcript

### M6. Missing anticipation / follow-through / overlap: everything lands on the same frame [M]
- Why: "Concepts like anticipation, follow through, and overlapping action can give your work the illusion of life" (YHN_auJU9Rs). Stiff motion = constant speed then abrupt stop. Everything arriving on the same keyframe is "twinning"/simultaneous movement, a classic beginner error (single-source snippet, page 403: artgideon.wordpress.com) [S for that phrase].
- Instead: offset layers by 2-5 frames, let secondary elements settle after the primary, use brief anticipation (a few frames opposite-direction) on hero moves only.
- Sources: YHN_auJU9Rs transcript ; MotionXP transcript ; https://rebusfarm.net/blog/follow-through-and-overlapping-action-the-animation-principle-that-prevents-stiff-motion (search snippet)

### M7. Idle filler motion: floating, breathing, wobbling, pulsing glows, looping blobs [M, C]
- Why: "Idle float/loop on a hero blob or icon that loops forever with no signal" and "Pulse-glow on a CTA" are listed tells (antislop-motion F-3, F-4). Hallmark's Never list: "a pulsing dot, a caret blinking past five beats, an infinite loop other than a loader". Kinetic-typography skill: "No idle filler motion (floating, breathing, wobbling) on diagrams, charts or text. If nothing should move, hold still."
- CONFLICT [C]: the Claude Remotion skill (rule 7) says "Idle elements breathe (sin-wave micro-motion)". And a measurement of Hormozi-style Shorts says a slow zoom drift keeps the frame from ever being fully static (single source). Resolution [I]: ONE deliberate camera move on the whole stage/footage (slow push-in, 2-4% scale over the scene) is fine; per-element sin-wave wobble is the tell.
- Instead: hold still; if the frame needs life, use one slow camera drift (2-4%) plus real content motion.
- Sources: antislop-motion ; Hallmark craft.md section 5 ; PHANTOMTONYT SKILL.md ; https://www.writepanda.ai/blog/hormozi-style-shorts-editing/ [S] ; claude-remotion-skill README

### M8. Wrong timings: entrances too slow, exits as slow as entrances, hold too short [M]
- Numbers for on-screen text/graphics in video (two independent AI-video-tooling guides agree closely; no hand-tested pro source found, so [M] not [H]):
  - Entrance 0.18-0.35 s (6-10 frames at 30 fps); hero slam 0.22 s
  - Exit faster: 0.12-0.18 s (4-8 frames); exits at 60-75% of entrance time
  - Hold: at least 0.35 s after landing for 1-4 word punchy kinetic phrases; about 0.8-1.0 s floor per readable 3-word card; "nobody reads text that is still moving"
  - Stillness beat 0.3-0.75 s right before a payoff
- UI reference [UI]: UI animations under 300 ms; button feedback 100-160 ms; modals 200-500 ms (Emil). General range 200-500 ms, larger/complex motion toward 400-500 ms (Val Head); NN/g: most animations 100-500 ms. In video, scale up for readability but the principle "entrances snappier than you think, exits faster than entrances" holds.
- Sources: PHANTOMTONYT SKILL.md ; https://easyvids.io/en/blog/article/typographie-cinetique/ ; https://www.nngroup.com/articles/animation-duration/ ; Val Head URL above ; Emil STANDARDS

### M9. Motion blur missing on fast moves, or applied to everything [M]
- Why: unblurred fast moves strobe/step (typical of code-rendered video with no shutter simulation); blur applied to every layer (including static backgrounds) is wasted render and softens text (Olaf).
- Instead: 180 degree shutter angle (After Effects default; film look uses -90 degree phase), enable only on layers that actually move fast; in Remotion use a camera/trail motion-blur component for fast foreground moves (verify the current package API in the Remotion docs before use).
- Sources: https://olafmotion.com/tips/motion-design-tips-guide/ ; Adobe Community thread https://community.adobe.com/questions-529/final-frame-in-animation-still-has-motion-blur-60182 (default shutter angle 180, phase -90)

### M10. Non-deterministic or CSS-driven animation in code-rendered video [H, official]
- Why: Remotion renders in parallel tabs; anything not driven purely by the current frame flickers or desyncs. Official rules: component must show the same visual every call, must not rely on frame order, must not animate when paused, must not rely on randomness (use Remotion's seeded `random()`).
- Instead: drive everything from `useCurrentFrame()`; no CSS transitions/animations/keyframes; wait for fonts and assets (`delayRender`, font loading) before measuring text; derive all timing from fps (no magic frame numbers).
- Sources: https://www.remotion.dev/docs/flickering ; https://www.rescroll.ai/blog/claude-code-remotion-motion-graphics-2026 ; claude-remotion-skill README (rule 8)

## A2. Effects and the "template look"

### E1. Effect dressing as decoration: glitch, light leaks, film burns, lens flares, spin/zoom whooshes [M]
- Why: "I was using transitions as decoration. I would drop in a glitch, a whip pan, a film burn just to make something look cool... it showed. My work ended up looking shallow and it looked amateur... throwing on more effects just made my work feel emptier." (YouTube FZS0olGLPIw transcript). "Spins, glitches and wipes on every cut scream template pack" (vortexxcel, vendor). Glitch/strobe "can feel dated quickly" (Inside Editors). Olaf: stacking glows, blurs and distortions without purpose is a core workflow mistake.
- Instead: every effect needs a one-sentence reason (builds rhythm, connects scenes, adds meaning). Prefer camera-logic transitions (push through an object, pull out to reveal, whip pan matched to the direction of motion). If used, real film material (scanned grain, real whip pans) beats a digital overlay pack, because it carries texture. Keep glitch/strobe to brief moments and check flash safety (see C-section; NN/g flags flashing as a seizure risk).
- Sources: https://www.youtube.com/watch?v=FZS0olGLPIw (transcript) ; https://vortexxcel.com/common-video-editing-mistakes/ ; https://insideeditors.com/video-editing-transitions/ ; https://www.nngroup.com/articles/animation-duration/
- Note: I could not find an authoritative critic source specifically banning lens flares/light leaks; the above covers the general "decoration without motivation" principle. Treat flares/leaks as "default off, allowed when motivated" [I].

### E2. Glow, bloom, aurora/mesh gradient backgrounds, floating blurred orbs, glassmorphism [H]
- Why: named tells in Krebs' 16-pattern list ("Large colored glows and colored box-shadows", "Glassmorphism", "Gradients everywhere"), Hallmark gate 29 (aurora/mesh blobs behind text, floating blurred orbs, chromatic halo/spotlight, coloured zero-offset glow shadow on dark), Designpixil ("Stock gradient blobs and glassmorphism panels doing the work that a real product screenshot should do"). Origin of the dark-glow aesthetic: statistical default of the model, not intent.
- Instead: flat or lightly grained surface; elevation via lightness and an offset+blur shadow; substitute REAL content (screen capture, photograph, data) for decorative blobs. One shadow at most. If an atmospheric look is the brief, at most two fixed bloom shapes of 20-30% of canvas, never animated (Hallmark "atmospheric" exception).
- Sources: https://www.adriankrebs.ch/blog/design-slop/ ; Hallmark gates.md ; https://designpixil.com/blog/ai-slop-design ; https://www.developersdigest.tech/blog/ai-design-slop-and-how-to-spot-it

### E3. Stacked "cinematic" finishing by default: gradient mesh + colour grade + grain + vignette + Ken Burns on every still [I]
- Evidence: this recipe is the explicit default of a popular Claude Remotion skill ("five-layer stack: bg mesh -> assets -> graphics -> grade -> grain+vignette", "every still gets Ken Burns"). No external critic named it, but it is exactly the "unmarked combination of generic defaults" the anti-slop filter defines as slop (muris11: slop is "the unmarked combination" repeated because nobody made a decision).
- Instead: choose finishing per project from the art direction; grain only if the style is filmic; Ken Burns only on stills where the move has a direction that serves the story (2-4% over the shot, not 15%).
- Sources: https://github.com/haidrrrry/claude-remotion-skill/blob/main/README.md ; https://github.com/muris11/anti-ai-slop

### E4. Default drop shadows / bevel / emboss / extruded 3D text [S, weak]
- Evidence is thin: the search turned up only tutorials teaching these, no critic. Hallmark: "One shadow at most", and flags "CSS bevels or embossing faking a physical object" as imitation material (gate 47c). Treat as default-off, judged by the squint test [I].
- Instead: type with weight/size contrast instead of effects; if depth is needed, one soft offset shadow with real light direction consistent across the piece.

### E5. Starfield / floating particles / dust motes as ambient filler [S]
- Hallmark: "never a starfield, a mouse parallax or an auto-rotating carousel" (hero rules). Also covered by M7 (idle filler motion). Particles are legitimate only when they represent something (data, fire, snow in the story).

## A3. Typography

### T1. Inter / Roboto / Open Sans / Poppins / Lato / system font as the display face; or the model's favourite alternates (Space Grotesk, Instrument Serif, Geist, Syne, Fraunces) [H]
- Why: "Inter used for everything, especially the centered hero headline" and "the same font combos over and over: Space Grotesk, Instrument Serif, and Geist" (Krebs). Anthropic's own frontend-design skill (as reported) warns that Claude "still tend[s] to converge on common choices (Space Grotesk, for example) across generations." Even the Remotion docs' sample prompt says "Create an animated title card using Inter," and the kinetic-typography skill defaults to Inter 800 plus Anton: the defaults leak even in anti-slop tooling [I].
- Counterpoint [C]: Hacker News commenters note these fonts are popular for good reasons and that Inter-on-everything pre-dates AI (https://news.ycombinator.com/item?id=47864393). Position: the font is not the sin; the ABSENCE of a decision is. Inter is fine if chosen on purpose and paired deliberately.
- Instead: choose one display face that carries personality and one readable body face; at most 2 families (Hallmark flags more than 3 as a reflex), at most 3 weights, picked as extremes (300 beside 800, or 400 beside 700). Rotate the pair per project; record it in the ledger (see B14).
- Sources: https://www.adriankrebs.ch/blog/design-slop/ ; https://claude-blog.setec.rs/blog/frontend-design-skills-fighting-ai-slop (secondary summary of Anthropic's Nov 12 2025 post) ; https://www.mania.design/blog/spot-the-slop-a-ui-designers-guide-to-fixing-ai-defaults/ ; Hallmark craft.md ; https://www.remotion.dev/docs/ai/skills

### T2. The "accented word": one word in a headline set apart by colour, italic serif, weight or underline [M, C]
- Why: Krebs lists "Serif italic for one accent word in an otherwise-Inter hero"; Hallmark treats an italic word inside a roman heading as a Floor violation (38i) and the coloured/weighted accented word as a reflex (38iii).
- CONFLICT [C]: kinetic typography genuinely uses a hero word per phrase (accent colour or different move). Resolution [I]: allowed when the emphasis tracks the spoken stress or the single idea of the beat; banned as an automatic styling habit applied to every headline/title card.
- Sources: Krebs ; Hallmark gates.md ; PHANTOMTONYT SKILL.md

### T3. Tracked all-caps micro-labels, "eyebrows" and badge pills above headings [M]
- Why: "Badge positioned right above the hero H1" and "All-caps headings and section labels" (Krebs); "the eyebrow" is a Floor-tier house rule in Hallmark (54, 67) and Designpixil lists "badge-pill labels above every section heading". In video: "CHAPTER 01", "FEATURE" tags and category chips on every scene.
- Instead: let the headline itself open the section; labels in the body face, sentence case, untracked, a step smaller.
- Sources: Krebs ; Hallmark gates.md ; https://designpixil.com/blog/ai-slop-design

### T4. Text too small to be the visual, or too much of it [H]
- Why: small text reads as captions, not design. Captions "tiny fonts, low contrast, walls of text, captions under platform UI" are the first caption crime (vortexxcel). Walls of text: "3 lines or more... a classic subtitle serves you better" (easyvids). Hallmark: more than ~80 words in any 900 px window is a Floor violation (web).
- Instead (kinetic/hero type): type fills 50-80% of frame width; 1-4 words per beat, at most 3 lines; one idea on screen at a time (PHANTOMTONYT). Hero words 180-320 px on a 1080x1920 canvas; support words 60-90 px (same source). For subtitles: 2 lines max, about 37-42 characters per line (JMU, BBC-derived).
- Sources: PHANTOMTONYT SKILL.md ; https://vortexxcel.com/common-video-editing-mistakes/ ; https://easyvids.io/en/blog/article/sous-titres-style-hormozi/ ; https://kreateflo.com/blog/when-to-use-one-word-captions-vs-multi-line-captions-1

### T5. Text on screen too briefly (cannot be read) [H]
- Why: BBC subtitle guidance: 160-180 words per minute, i.e. about 0.3 s per word minimum; a 4-word subtitle stays up at least about 1.2 s. Netflix: max 20 characters per second for adults (17 for children), about 17 cps in many broadcast guides. Documented user complaint about an AI explainer tool: "diagrams don't stay on the screen long enough for new learners to process"; "second slide appears for 1 second" (HN Golpo thread).
- Instead: hold time = max(0.8 s, 0.3 s x word count) for readable text; for single-word kinetic beats the word may be shorter but not below 0.5 s per card (below that "nobody reads, all that remains is flicker", easyvids). If the text will not fit the time, cut words rather than speeding up (PHANTOMTONYT).
- Sources: https://www.bbc.co.uk/accessibility/forproducts/guides/subtitles/ ; https://www.clevercast.com/bbc-subtitling-guidelines/ ; https://meetwave.io/blog/subtitle-reading-speed (Netflix cps) ; https://news.ycombinator.com/item?id=44891090

### T6. Centered-everything lockups with no primary axis [M]
- Why: "Centered hero set in a generic sans" (Krebs); Designpixil: "Everything centered, because centered is the safe default"; Hallmark 6b: title, lede, action and mark all on one centred axis is a reflex.
- Instead: choose a primary axis (left-biased, right-biased, top- or bottom-weighted); at most two centred elements and break one alignment. For kinetic/poster type, centred is legitimate but should be a choice.
- Sources: Krebs ; Designpixil ; Hallmark gates.md

### T7. Letter-by-letter and per-word tracking animation without checks [S]
- Only one source (PHANTOMTONYT failure table): clipped words in masks when line-height is too tight (use 0.92-1.0 with padding on masked lines), fonts not loaded in the render, wrong font in render. I found no credible pro source on "tracking animation abuse"; treat the general claim as unverified [I]. Practical rule: letter stagger 25-60 ms per letter, whole word under 0.5 s; verify no clipping on a rendered still.

### T8. Display type spacing defaults [S]
- Hallmark craft.md: display tracking -0.02 to -0.04em on a regular-width face (0 to -0.015em on condensed/heavy), line-height 1.0-1.15 (1.2 reads as inherited); uppercase heads that can wrap never below 1.0. Single-source web guidance; apply to titles in video as a starting point.

## A4. Colour

### C1. Purple/indigo-to-blue gradients; "VibeCode purple"; Tailwind indigo-500 [H]
- Why: the single most cited tell. Krebs ("VibeCode Purple"), mania.design, 925 Studios, Designpixil, Hallmark 2a/74 (Floor: purple-to-blue, purple-to-pink or cyan-on-dark gradient). Cause: training-data statistics; Tailwind's creator joked he "would like to formally apologize for making every button in Tailwind UI bg-indigo-500" (quoted via 925 Studios; single secondary source).
- Counterpoint [C]: HN commenters note these were common human web patterns pre-AI (https://news.ycombinator.com/item?id=47864393). The tell is "unmotivated default", not the colour itself.
- Instead: one anchor hue derived from the brief or subject, one accent used as a signal under about 5% of the frame (Hallmark default posture), tinted neutrals; colours named by function, not `gradient-start`/`gradient-end` (mania). Mix palettes in OKLCH.
- Sources: Krebs ; https://www.925studios.co/blog/ai-slop-design-tells ; Designpixil ; Hallmark craft.md

### C2. Permanent dark mode, neon on black, grey body text with weak contrast [M]
- Why: Krebs: "Perma dark mode with medium-grey body text and all-caps section labels" and "barely passing body-text contrast in dark themes". Generated dark themes "routinely ship body text that fails WCAG AA" (developersdigest summary). 
- Instead: choose light vs dark per brief; contrast 4.5:1 for body (3:1 for large text/icons); on photographic or moving backgrounds use a thick outline or soft shadow, not a bar (easyvids), and verify by sampling the background under the text.
- Sources: Krebs ; https://www.developersdigest.tech/blog/ai-design-slop-and-how-to-spot-it ; easyvids Hormozi guide

### C3. Rainbow / more than one accent colour / several emphasis mechanisms [H]
- Why: "Two accent colours turn the video into a Christmas tree" (easyvids); one emphasis mechanism per video holds across creators (writepanda, single study); kinetic-typography skill: one accent colour for the key word only; Hallmark: one accent. "The moment an edit mixes bold, color highlights, and boxed words in the same video, it stops reading as confident and starts reading as noisy."
- Instead: one accent hue, one emphasis device (weight OR colour OR size), repeated identically.
- Sources: https://easyvids.io/en/blog/article/sous-titres-style-hormozi/ ; https://www.writepanda.ai/blog/hormozi-style-shorts-editing/ ; PHANTOMTONYT SKILL.md ; Hallmark craft.md

### C4. Pure #000 / #fff and untinted neutrals [S]
- Hallmark gates 7a/22: tint neutrals toward the anchor hue (chroma >= 0.005 in OKLCH). Single source, web-derived. Cheap to check, low risk to adopt.

### C5. Banding in dark gradients and generation-loss compression [S, technical]
- From search snippets only (not read in depth): banding appears in large smooth gradients, especially dark ones, after 8-bit H.264 compression. Instead: add fine grain/noise dither to gradients before encode, export a high-quality master, upload once at native 1080x1920 (anything smaller "gets upscaled and looks soft next to native uploads", Clipzi). Verify by viewing a still of the darkest gradient area at 100% after the final encode.
- Sources: https://clipzi.app/en/blog/shorts-tiktok-reels-safe-zones ; https://unifab.ai/resource/what-is-color-banding (snippet)

## A5. Composition and layout

### L1. Three identical icon-topped cards; bento grids; stat banner rows; numbered 1-2-3 steps [H]
- Why: Krebs lists identical icon-topped feature cards, numbered "1, 2, 3" step sequences, and stat banner rows; Designpixil: "A row of three feature cards, equal width, thin gray border, generic line icon"; Hallmark gate 3; the muris11 filter names "three identical cards". In video these appear as a grid of equal tiles all staggering in.
- Instead: vary size by importance, make one element dominant, inline icons or none, no boxes (whitespace, then hairline, then tinted well, then card, climbing different rungs in different places).
- Sources: Krebs ; Designpixil ; Hallmark ; https://github.com/muris11/anti-ai-slop

### L2. Uniform radius, padding, shadow and height everywhere [M]
- Why: "Same padding, same radius, same card height across the whole screen... nothing leads your eye because everything is shouting at the same volume" (mania). Designpixil: "Uniform 8px radius and identical shadows on every surface".
- Instead: deliberate variation; one radius per nesting level, concentric (`inner = outer - padding`).
- Sources: mania ; Designpixil ; Hallmark craft.md

### L3. Coloured left/top border stripe on cards [M]
- Why: "colored left borders are almost as reliable a sign of AI-generated design as em-dashes for text" (designer quoted by Krebs); mania calls it "that damn left-edge coloured line".
- Sources: Krebs ; mania ; Hallmark gate 3

### L4. Emoji used as icons, nav glyphs or caption decoration [H]
- Why: "Sidebar or nav with emoji icons" (Krebs); Hallmark 30a (Floor); "an emoji in every card... break alignment, render differently across devices and add noise" (easyvids); the "2021 clone look" of Hormozi captions includes emoji and meme inserts (writepanda).
- Instead: one icon library or custom SVG, or typography only.
- Sources: Krebs ; Hallmark gates ; easyvids ; writepanda

### L5. Fake or meaningless data: invented metrics, placeholder names, Lorem ipsum, "trusted by" strips, counters that count up for no reason, fake dashboards [H]
- Why: authenticity slop (muris11 P5), Hallmark 46a (invented metric/testimonial/logo wall is a Floor failure), 19 (placeholder names like Jane Doe, Acme), 46b (a bare figure as the only headline), Designpixil ("Trusted by" strip with placeholder logos). Counters: the Hallmark number-tick recipe permits count-up only for real figures, from the previous value, 400-800 ms with ease-out.
- Instead: real numbers from the brief with source; if none exist, use a text slot or omit; count-up only when the number is the point and is real; pair a figure with the line that says what it means.
- Sources: Hallmark gates.md and microinteractions.md ; muris11 repo ; Designpixil

### L6. Drawn stand-ins where the real thing belongs: gradient blobs, CSS "product UI", fake browser chrome (traffic-light dots), generic SVG illustrations [M]
- Why: "AI tools default to gradient blobs because real screenshots are risky. A real screenshot, even cropped tight, is the single biggest credibility upgrade." (uimotionprompts). Hallmark 47a (hand-drawn browser bar/OS title bar, Floor), 80/81/84 (drawn illustration, empty picture, fake product).
- Instead: real screen capture (cropped tight, shown in a believable state), real footage, real photograph; or type at scale. Rebuilding a real screen in code is fine only if faithful.
- Sources: https://uimotionprompts.com/blog/how-to-fix-ai-slop-website ; Hallmark gates.md ; https://www.rescroll.ai/blog/claude-code-remotion-motion-graphics-2026

### L7. Text or key content in platform-UI zones or outside broadcast safe areas [H]
- Numbers (vertical 1080x1920): strictest universal box x 120-880, y 290-1240, i.e. top 290 px, bottom 680 px, left 120, right 200 (Clipzi, combining TikTok/Reels/Shorts). Meta's own guidance: keep 14% top, 35% bottom, 6% each side free (about 269 / 672 / 65 px). The kinetic-typography skill uses "no text in the bottom 670 px or top 270 px". Other checkers publish smaller ranges (150-250 top, 420-670 bottom, 130-190 right), so use the strictest.
- Broadcast/horizontal: action-safe about 90% of frame, title-safe about 80%.
- [C] on exact pixels across sources; use the strictest values, since apps change often.
- Sources: https://clipzi.app/en/blog/shorts-tiktok-reels-safe-zones ; https://smarttoolverse.com/tools/social-media-safe-zone-tool ; https://www.melliusai.com/video-safe-margins ; PHANTOMTONYT SKILL.md

### L8. "Everything visible at all times": screens wiped and refilled, dense diagrams with no pacing [S]
- HN user feedback on an AI explainer product: diagrams do not stay long enough; "the machine doesn't understand that the screen shouldn't be completely wiped all the time"; fills in "erratically, even text. No human does that"; "printing more than drawing"; the same product character looked different in every scene (https://news.ycombinator.com/item?id=44891090).
- Instead: progressive disclosure, one idea per screen, build the diagram in the order the explanation unfolds, keep objects on screen across beats and change them rather than wiping.

## A6. Transitions

### X1. A transition effect between every pair of shots (spin, zoom, glitch, whoosh wipes) [H]
- Why: "Over-transitioning: spins, glitches and wipes on every cut scream template pack. Fix: hard cuts 95% of the time; save transitions for chapter changes." (vortexxcel, vendor; the 95% is that vendor's heuristic [S]). "When every shot has a crazy transition, none of them stand out" (FZS0olGLPIw). Inside Editors: "A straight cut is the default editing tool and usually the strongest choice." Reddit threads "useless transitions... overused... cliche" (r/videography) and "overused editing technique that screams amateur" (r/editors) exist but could not be opened [snippets only].
- Instead: cut by default; transition only when it carries meaning (time, place, chapter). Transitions "with direction": the camera/object motion carries across the cut (match direction, speed and axis; PHANTOMTONYT: "a scene's exit sets up the next entry: same axis, same direction, similar speed. Carry one object across the change instead of crossfading").
- Sources: https://www.youtube.com/watch?v=FZS0olGLPIw ; https://vortexxcel.com/common-video-editing-mistakes/ ; https://insideeditors.com/video-editing-transitions/ ; PHANTOMTONYT SKILL.md

### X2. Crossfading everything [M]
- Why: "overusing dissolves can make pacing feel sluggish" (Inside Editors); "a slideshow" is the failure mode of "fades, long holds, same move every time" (PHANTOMTONYT).
- Instead: dissolves only for time passage/mood shift; otherwise cut or carry an object.

## A7. Sound

### S1. Stock whoosh on every move / meme SFX (vine boom etc.) on every punch-in [C, weak]
- Honest status: I found no authoritative pro source on SFX restraint. One vendor says silent transitions feel cheap and recommends subtle whooshes "felt, not noticed" (vortexxcel); another says the caption animation should be "felt, never noticed" (easyvids) and the 2021-clone look includes meme inserts (writepanda). Treat as a judgement rule [I]: sound effects must be tied to a visible event on an exact frame, be sparse (not one per element), and be mixed low; no meme SFX unless the brand is meme-native.

### S2. Music louder than voice / not ducked [M, numbers C]
- Duck 10-14 dB (vortexxcel), 12-15 dB (freeaudiolab), up to 18-25 dB under speech with voice near -14 LUFS (zella). The spread suggests different reference points. Recommendation [I]: music bed about 12-18 dB below speech peaks while speaking, auto-ducked with smooth attack/release, then confirm intelligibility by listening.
- Sources: https://vortexxcel.com/common-video-editing-mistakes/ ; https://freeaudiolab.com/how-to-mix-vocals-and-background-music ; https://zellahq.com/blog/music-ducking-explained/

### S3. Wrong loudness; the "loudness war" [H]
- YouTube normalises to about -14 LUFS integrated; master to -14 LUFS with true peak no higher than -1 dBTP; louder masters are simply turned down and lose dynamics (many sources: https://valmera.io/tools/audio-loudness-targets , https://audio.rswaver.com/blog/youtube-loudness-standards.html , https://www.audio2time.com/audio-loudness-standards/). Apple Podcasts asks -16 LKFS.

### S4. Cuts and hits off the beat; captions late [M]
- Words appearing after they were spoken "read as software lagging behind"; ~3-4 frames (0.1 s) at 30 fps starts to show; start the entrance BEFORE the word so it lands on the stressed syllable (easyvids). The kinetic skill says land hits 2-3 frames early. Short-form pacing guides say cuts landing on beats feel musical; cuts fighting the audio rhythm feel choppy (Shortzly).
- Sources: https://easyvids.io/en/blog/article/typographie-cinetique/ ; PHANTOMTONYT ; https://shortzly.com/blog/short-form-video-pacing-editing-guide

## A8. Assets: stock and AI-generated

### AS1. AI-generated imagery/video with continuity failures [M]
- Tells that remain (mid-2026): physics that almost works (no spill, weightless drops), lighting that changes between cuts, faces that hold too still (no blink/breath/weight shift), audio slightly off the picture, plastic skin/surfaces. Tells reported as largely solved on flagship models: six-fingered hands, garbled text, strobing flicker (single vendor blog, so [S] on the "solved" claim; dated quickly). User reports on an AI explainer tool: the same product/character looks different in every scene.
- Instead: do not use generated people/footage unless unavoidable; reuse a fixed style reference and lighting block verbatim across shots; keep motion graphics in code (deterministic, editable) rather than generated pixels.
- Sources: https://prompt-architects.com/blog/30-why-ai-videos-look-generic ; https://news.ycombinator.com/item?id=44891090 ; https://www.eesel.ai/blog/claude-motion-review (Claude Motion uses code, no video model)

### AS2. Stock-photo walls and generic stock people [M]
- Hallmark 83 (photo wall reads as stock gallery), 81 (empty picture), Designpixil ("replace the illustration layer with your product"). Use the user's own material.

### AS3. Formulaic "AI explainer house styles" (whiteboard line art, Vox paper-collage, black-and-white outline strokes) [I]
- Observation: at least six separate tools market the identical Vox-style paper-collage recipe (Cliptude, VioCine, Kapwing, Scenema, etc.), and the whiteboard-explainer tool drew "that same cartoonish-AI-slop style" complaints from HN users (https://news.ycombinator.com/item?id=44891090). A style adopted by many tools becomes a template tell. Do not default to these; if used, add something only this project has.

## A9. Short-form video editing slop

### V1. Metronomic cutting: a cut every 0.5-1 s with no reason [C]
- Pacing guidance conflicts on numbers: change something (cut, punch-in, caption pop, b-roll) every 1.5-3 s (vortexxcel Shorts guide, Shortzly for TikTok 1.5-3 s, Reels 2.5-4 s, Shorts 3-5 s); "Hormozi style" described as jump cuts every 1-3 s (Montage); but a frame-by-frame measurement of three actual Hormozi Shorts found HARD CUTS only every 3.5-5.6 s, landing on idea boundaries, with constant slow zoom drift and alternating wide/tight crops carrying the energy (writepanda, single study).
- What is consistent: cuts must be motivated (semantic), not on a timer; a monotone cut rate "is one of the top causes of mid-clip drop-off" (Shortzly); nothing should stay visually unchanged for 10+ s (vortexxcel: use the 3-5 s rule: cut, punch-in, b-roll or graphic).
- Instead: cut on idea/sentence boundaries; vary rhythm (cluster fast cuts at high energy, slow for emphasis); keep any gap without visual change under about 5 s, never over 10 s; cut rate for talking head about 3-5 s hard cuts with punch-ins between.
- Sources: https://shortzly.com/blog/short-form-video-pacing-editing-guide ; https://www.writepanda.ai/blog/hormozi-style-shorts-editing/ ; https://montage.app/blog/hormozi-style-editing ; https://vortexxcel.com/youtube-shorts-editing-guide/

### V2. Punch-in on every sentence; auto-zoom by default [M]
- Montage: digital punch-ins of roughly 10-20% alternating between a medium and a tighter frame. Writepanda: alternate between about two crop levels so each cut registers as escalation. Search results show AI editors auto-zooming clips by default and articles on disabling it (titles only; not read). Zooms crop the frame: source from 4K or the punch-in softens (Montage).
- Instead: two crop levels maximum, alternating on semantic cuts; no zoom just because a sentence ended; hold a slow 2-4% drift between cuts.

### V3. Caption crimes [H]
- Walls of text; tiny or low-contrast type; captions under platform UI; a different effect on each card (spin, bounce, shake); text filling a third of the frame; 3+ lines; an emoji in every card; unproofread transcripts ("mangled names, wrong numbers... the text is displayed huge, so the error is too") (easyvids, vortexxcel, Montage).
- Single-word flashing: "Flashing a single word on screen every 200 milliseconds kills your viewer retention" (Kreateflo, editor opinion [S]); at about 170 wpm single-word captions update every 350 ms; use single-word for hook accents (first ~2 s, 0-15 s clips), 2-5 word blocks for the body; below 0.5 s per card nobody reads (easyvids).
- Style spec that two sources roughly agree on: 1-4 words per card (median 3), heavy sans, thick outline or soft shadow instead of a box, ONE entrance effect repeated identically, ONE accent colour on one or two words per sentence, ONE emphasis mechanism (weight). Contradictions between sources: all-caps (easyvids, Montage) vs mixed case (writepanda); lower third (easyvids) vs 48-66% down the frame (writepanda). Resolve by keeping the block inside the safe box (y 290-1240 on 1080x1920) and testing legibility on a phone.
- "The animation should be felt, never noticed. If a viewer can describe your text effect afterwards, it was too strong." (easyvids)
- Sources: https://easyvids.io/en/blog/article/sous-titres-style-hormozi/ ; https://www.writepanda.ai/blog/hormozi-style-shorts-editing/ ; https://montage.app/blog/hormozi-style-editing ; https://kreateflo.com/blog/when-to-use-one-word-captions-vs-multi-line-captions-1

### V4. The "2021 clone look": ALL-CAPS caption walls + emoji + meme inserts + flames/arrows + green-screen b-roll + a sound effect every second [S-M]
- Writepanda: "now signals low-effort content farming to viewers who have seen ten thousand of them". Montage: "everyone in your niche already does it... A clean, well captioned, well lit clip now stands out more in a feed where every competitor is doing word by word yellow." Apply the style only when the content survives it (dense, declarative speech); it flattens nuance and fails on meandering speech.

### V5. Slow intro, dead air, endless outro, flat energy [M]
- Cold-open on the strongest moment; trim dead air (vortexxcel claims pros trim 15-25% invisibly [S]); no logo sting before the hook; one-sentence outro; vary pace so there is an energy curve (hook at peak, payoff at 70-80%) (Shortzly). Retention numbers on these blogs are not research-grade.
- Sources: https://vortexxcel.com/common-video-editing-mistakes/ ; Shortzly

### V6. Inconsistent colour between shots; unmatched exposure [S]
- "Match shots first, grade for style second" (vortexxcel). Standard craft; low-risk.

## A10. Code-generated video (Claude + Remotion) specific

### K1. Default look: white text in the default browser font, absolute pixel positions picked by hand [S]
- "The code above renders white text in the default browser font... to look like your brand you need to load your fonts, set exact colours, design a container, and tune easing so the motion feels intentional rather than mechanical." Also: Remotion has no idea where the speaker's face, hands or burned-in captions are; positions picked by hand land on faces. (Rescroll)
- Instead: a theme file (colours, fonts, curves), layout derived from measured safe areas, and rendered-still verification for overlap with faces/captions.

### K2. Shipping unverified renders [H]
- Claude only sees a frame if it renders a still and inspects it. Both the Claude Remotion skill (rule 10: render, extract frames, inspect, fix, re-render) and Hallmark (hero built alone, rendered and reviewed cold; a fresh-context reviewer has the last word) make the render-look-fix loop mandatory. mania.design: "the bottleneck is the moment of judgment between generating a thing and shipping it."
- Sources: claude-remotion-skill README ; https://github.com/nutlope/hallmark ; mania ; Rescroll

### K3. Wrong frame rate / drift: composition fps differs from source footage; hand-counted frame numbers [S]
- "Get the frame rate wrong... and every graphic you time later drifts." Derive timing from fps and transcript word timestamps; accumulate boundaries in whole frames from absolute transcript markers instead of chaining durations (rounding error accumulates) (easyvids).
- Sources: Rescroll ; easyvids kinetic typography

---

# B. POSITIVE TASTE PRINCIPLES (what pro work does)

1. **Motion exists to communicate.** "The real purpose of motion design is to communicate something... movement with purpose, not just movement for its own sake. Good motion can actually be subtle." Test: "does removing it change what the viewer understands?" If no, cut it. [M: YHN_auJU9Rs; antislop-motion; Hallmark "Motion has a job or it is cut"]
2. **Design the single frame first.** "Animating bad design is like polishing a turd." Learn hierarchy, proportion, proximity, repetition, alignment, contrast, type and colour before motion; "master the basic principles of graphic design first: rhythm, contrast, hierarchy" (YHN_auJU9Rs, Nowack Design). [M]
3. **Motion is a magnifier; spend it on one thing at a time.** Decide the hierarchy, animate top-down, leave the rest still. One focal animation per beat. [H]
4. **Lead the eye.** Direction of travel is a tool: pick one main axis for the piece, use the other directions for meaning; the exit of one scene sets up the entry of the next (same axis, direction, similar speed). [M: Nowack, PHANTOMTONYT]
5. **Restraint is the signature.** One accent colour, one emphasis device, two font families, three weights, one entrance vocabulary of 3-5 moves, one camera drift. Hallmark's pre-emit critique axis "Restraint: lost something you liked" is the right bar. [H]
6. **Specificity over category.** Replace "modern and clean" with named references and decisions. Cap the palette before generating (one accent, two neutrals, real hex values), write tokens down, use real content. Headlines state claims in the owner's nouns, not categories ("Close your books in a day, not a week" vs "AI-powered workflow automation"). [M: Designpixil, mania, Hallmark]
7. **Physical plausibility and weight.** Things accelerate, decelerate, overshoot slightly, settle; secondary parts follow through; layers overlap instead of landing on one frame. Choose easing to match what the object IS (beach ball vs bowling ball). [M: MotionXP, YHN_auJU9Rs]
8. **Rhythm comes from contrast.** Fast beside slow, stillness before the payoff (0.3-0.75 s), an energy curve across the piece; same-speed-throughout reads as mechanical. [M: PHANTOMTONYT, Shortzly]
9. **Context/theme drives style.** Define 3-5 keywords for the piece and test every effect against them: gritty = choppier, lower frame rate, texture; tech = smoother, calculated (Nowack). A style can be anything as long as it is consistent with its theme. [S-M]
10. **Real material beats decoration.** Real screenshots, footage, data and numbers (cropped tight, in a meaningful state) are the biggest credibility upgrade; generated stand-ins and gradient blobs are the tell. [M]
11. **Sync to the voice and the beat.** Land on the stressed syllable; start the entrance early so the END of the animation hits the word; build from transcript word timestamps, never by eye. [M]
12. **Type fills its role.** If the type is the visual, make it fill 50-80% of the width and carry extreme contrast; if it is a caption, keep it small, quiet and inside the safe box. Do not blur the two roles. [M]
13. **The review loop is part of the craft.** Render, look at stills at multiple timestamps, squint-test hierarchy, check on a phone-sized frame, then have a fresh-context reviewer score it (Hallmark's six axes: Philosophy, Hierarchy, Execution, Specificity, Restraint, Variety; anything under 3 triggers a revision). mania.design's three questions: Does this feel like it came from somewhere? Does it have a voice? Would I notice if it disappeared? [M]
14. **Slop is the UNMARKED combination, not any one technique.** Use the purpose test (one honest sentence on why this technique serves this piece) and the convergence test (does the same technique show up across unrelated pieces for no reason?). A gradient, a card grid or Inter is fine when chosen. [M: muris11; counter-evidence from HN that most of Krebs' patterns existed before AI]
15. **Break the studio's own sameness (convergence control).** Models return the statistical mean; even anti-slop skills ship their own defaults (Inter + Anton, #111111 / #f4f1ea / #ff4d2e, fade+rise+scale entrances, grain+vignette stacks), so repeated runs recreate a new house-slop [I, strong]. Keep a ledger of each finished video's fingerprint (hue, font pair, easing family, layout archetype, transition set, music/energy) and require the next to differ on at least 3 of 6 axes, as Hallmark does for web builds (gates 8 and 32). Start every project from a written art direction (keywords, references, constraints) rather than from model defaults.
16. **Use the tool for scaffolding, keep the judgment human-shaped.** "Use the tools for the scaffolding... then stop and ask the only questions that matter" (mania). Code-generated motion is great for deterministic edits (change one number, rest stays put; eesel review of Claude Motion) but cannot supply taste by itself.

---

# C. MACHINE-CHECKABLE LIST

Severity: FAIL (fix before delivery), WARN (confirm or justify in the build notes), NOTE (ledger/logging). Thresholds marked (h) are my heuristics; the rest come from a cited source.

## C1. Static checks on source (TSX/CSS/JSON/theme files)

| ID | Check | Rule / threshold | Sev |
|----|-------|------------------|-----|
| S01 | Frame-driven only | No CSS `transition`, `animation`, `@keyframes`, `setTimeout`, `setInterval`, `requestAnimationFrame`, `Math.random()` inside compositions; use `useCurrentFrame()` + seeded `random()` (Remotion docs) | FAIL |
| S02 | Easing declared | Every `interpolate()` driving a visible move has an `easing:` (or is routed through a `spring`) unless tagged `constant`; flag plain linear (M1) | WARN |
| S03 | Easing family size | Count distinct curves/spring configs: 2-4 expected; exactly 1 = WARN ("single easing everywhere", M2); more than 5 = WARN (h) | WARN |
| S04 | No default springs with visible bounce | spring configs with low damping/high overshoot (e.g. damping below about 12 at mass 1 / stiffness 100) must be justified on one element class (M5) | WARN |
| S05 | Timing derived from fps | No literal frame numbers outside a timing/theme module; durations expressed as seconds x fps (Rescroll, skill rule 8) | WARN |
| S06 | Fonts | Distinct families <= 2 (+1 mono for code); weights <= 3; display face not in {Inter, Roboto, Open Sans, Poppins, Lato, system-ui}; faces in {Space Grotesk, Instrument Serif, Geist, Syne, Fraunces} flagged "confirm intent"; fonts loaded before text measurement (`delayRender`/font loader) | WARN/FAIL for unloaded fonts |
| S07 | Colour tokens | All colours come from one theme/token file; no inline hex outside it; pure `#000`/`#fff` literals flagged (C4) | WARN |
| S08 | Slop palette | Any gradient/stop with hue in about 250-320 deg (indigo/violet/purple-blue) or hex in the Tailwind indigo/violet families (#6366f1, #8b5cf6, #7c3aed, #4f46e5 and neighbours); cyan-on-dark gradient | FAIL unless brief explicitly requires |
| S09 | Accent discipline | Number of distinct accent hues in the palette = 1 (plus tinted neutrals); gradients with more than 3 stops | WARN |
| S10 | Glow / glass | `backdrop-filter: blur`, large `filter: blur(` on decorative shapes, coloured zero-offset `box-shadow`/`text-shadow`, radial-gradient "orbs" behind text (E2) | WARN |
| S11 | Card tells | `border-left` / `border-top` of 3-4 px in an accent colour on a card; three equal-width sibling cards each containing an icon + heading + text (L1, L3) | WARN |
| S12 | Emoji | Any emoji code point in on-screen strings or icon slots (L4); exception: user-supplied copy that contains them | FAIL |
| S13 | Placeholder/fake copy | Lorem ipsum, "Jane Doe", "John Doe", "Acme", "Nexus", "Trusted by" with no real logos; numeric stats without a source field in the brief (L5) | FAIL |
| S14 | Buzzword copy | seamless, robust, empower, supercharge, elevate, effortless, unlock, unleash, next-generation, world-class, best-in-class, industry-leading, mission-critical, future-proof, "game-changer", "journey", "reimagine"; three-adjective triads ("Fast. Simple. Powerful.") | WARN |
| S15 | Idle loops | `Math.sin(frame ...)` or modulo-driven opacity/translate/scale on non-camera elements (floating, breathing, pulsing glow) (M7, h) | WARN |
| S16 | Fake chrome | Hand-drawn traffic-light dots / URL pill / OS title bar built from divs (L6) | WARN |
| S17 | Ken Burns / grain / vignette defaults | Same grain+vignette+mesh stack present in every composition, or Ken Burns applied to 100% of stills (E3, I) | WARN |
| S18 | Entrance vocabulary | Count distinct entrance move types: >= 3 for scenes with >= 6 animated elements; one move type used on > 80% of elements = WARN (M3, h) | WARN |
| S19 | Transition budget | Non-cut transitions <= 5% of cuts (X1, vendor heuristic) and <= 2 distinct transition types per video (h); glitch/whoosh/spin transition between every scene = FAIL | WARN/FAIL |
| S20 | Exit rule | For each animated element: exit duration <= 75% of entrance duration (M8, Hallmark) | WARN |
| S21 | Stagger budget | Per-item stagger 30-80 ms (about 1-2 frames at 30 fps for fine items, up to 5 frames for blocks); total group stagger <= 0.5 s (M4) | WARN |
| S22 | Entrance duration | Text/graphic entrances 0.18-0.35 s typical, hard cap 0.8 s (M8) | WARN |

## C2. Timeline/copy checks (computed from composition data)

| ID | Check | Rule / threshold | Sev |
|----|-------|------------------|-----|
| T01 | Hold time | visible text hold >= max(0.8 s, 0.3 s x word count) for readable text; hold after landing >= 0.35 s for 1-4 word beats (BBC; PHANTOMTONYT) | FAIL |
| T02 | Reading speed | on-screen text rate <= 17 characters/second (up to 20 for adult subtitles; <= 180 wpm) (BBC, Netflix) | FAIL |
| T03 | Words per card | captions/kinetic cards 1-4 words (<= 5 for body captions), <= 2 lines (captions) / <= 3 lines (kinetic) (easyvids, PHANTOMTONYT) | WARN |
| T04 | Min card duration | no caption/word card shorter than 0.5 s (easyvids); floor 0.8 s for grouped captions | FAIL |
| T05 | Caption sync | caption entrance starts so animation END lands at or up to 3 frames before the spoken word timestamp; never after (easyvids, PHANTOMTONYT) | FAIL if late > 3 frames |
| T06 | Concurrent motion | at any frame the number of elements with non-trivial velocity <= 3 (strong-motion elements <= 2) (Olaf; h) | WARN |
| T07 | Visual-change gaps | longest interval with no cut/punch-in/graphic/caption change <= 5 s typical, FAIL at > 10 s for short-form (vortexxcel, Shortzly) | WARN/FAIL |
| T08 | Cut rhythm | compute inter-cut intervals: median 2-5 s for short-form talking head; coefficient of variation >= 0.25 (not metronomic) (h from Shortzly "monotone cut rate") | WARN |
| T09 | Emphasis mechanisms | at most ONE emphasis device in captions (weight OR colour OR box), one accent hue, one entrance effect (easyvids, writepanda) | WARN |
| T10 | Fingerprint ledger | compare this video's fingerprint (anchor hue, font pair, easing family, layout archetype, transition set, music/energy profile) with the last 3 entries; require >= 3 of 6 axes different (Hallmark 8/32 adapted) | NOTE -> WARN |
| T11 | Real-data provenance | every numeric claim on screen maps to a field in the brief/source with citation (L5) | FAIL |

## C3. Rendered-frame and audio checks (ffmpeg / frame sampling / image analysis)

| ID | Check | How | Rule / threshold | Sev |
|----|-------|-----|------------------|-----|
| F01 | Render-then-look | extract stills at scene start, scene mid, mid-transition, last frame, plus hero-word landing frames (ffmpeg `-ss`), and view them | mandatory before delivery (skill rule 10; Hallmark) | FAIL if skipped |
| F02 | Safe zone | text bbox from layout data or OCR on stills | 9:16: inside x 120-880, y 290-1240 of 1080x1920; 16:9: inside 90% frame (text at least 5% margins; 10% preferred) (L7) | FAIL |
| F03 | Face overlap | face detector on stills | graphic/caption bbox does not overlap the speaker's face/hands (Rescroll) | FAIL |
| F04 | Contrast | sample background pixels under each text bbox | body/caption text >= 4.5:1 (large >= 3:1), after outline/shadow considered (C2) | FAIL |
| F05 | Text fill | measure hero text width | kinetic hero type 50-80% of frame width; captions not > about 33% of frame area (PHANTOMTONYT, easyvids) | WARN |
| F06 | Squint test | blur/downscale a still to about 10% and check one clear focal point | exactly one dominant region (Hallmark "survives the squint test") | WARN |
| F07 | Flash safety | luminance frame-diff across 1 s windows | no more than 3 general flashes in any 1 s window (WCAG 2.3.1 threshold; NN/g warns about flashing/strobe) | FAIL |
| F08 | Motion blur / strobing | check fast-moving elements across consecutive frames | displacement per frame of a fast element above about 1/4 of its width with no blur = WARN (h) | WARN |
| F09 | Banding | inspect darkest gradient region of final encode at 100% | visible steps = add grain/dither, raise bitrate/bit-depth (C5) | WARN |
| F10 | Resolution/fps | `ffprobe` | master matches platform spec (1080x1920 @ source fps), no upscaled lower-res inserts (Clipzi) | FAIL |
| F11 | Loudness | `ffmpeg -af ebur128` or `loudnorm` | integrated -14 LUFS (+/-1), true peak <= -1 dBTP (S3) | FAIL |
| F12 | Ducking | RMS of music vs speech windows | music at least about 12 dB below speech peaks while speaking (S2, range 12-18) | WARN |
| F13 | SFX density | count SFX events per minute and ensure each is within +/-2 frames of a visual event | sparse, synced (S1, judgement) | WARN |
| F14 | Palette audit | k-means of dominant colours across sampled frames | one anchor hue + one accent; purple-blue gradient dominance = FAIL (C1) | WARN/FAIL |

## C4. Pre-delivery gate (summary Claude should run)

1. Write the art direction (3-5 keywords, references, palette tokens, font pair, easing family) BEFORE coding; compare with the ledger.
2. Build the first scene alone, render a still and a short clip, review it cold (Hallmark workflow), then build the rest.
3. Run S01-S22 and T01-T11; fix FAILs; justify WARNs in the notes (waiver rule: a waiver must give the guard evidence and a page-specific reason, as in Hallmark).
4. Render, extract stills at the F01 timestamps, run F02-F10; listen/measure F11-F13.
5. Score the pre-emit critique axes 1-5 (Philosophy, Hierarchy, Execution, Specificity, Restraint, Variety); anything under 3 triggers a revision.
6. Log the fingerprint (T10).

---

# D. SOURCES (with what was actually read)

Read in full or substantially:
- Krebs, "Scoring Show HN submissions for AI design patterns": https://www.adriankrebs.ch/blog/design-slop/ (16 patterns; 1,590 sites; 22% heavy, 32% mild, 46% clean; Playwright/DOM-CSS method, 5-10% false positives)
- DevelopersDigest summary of Krebs: https://www.developersdigest.tech/blog/ai-design-slop-and-how-to-spot-it
- HN discussion of Krebs (333 pts, 235 comments; counter-evidence): https://news.ycombinator.com/item?id=47864393
- Mania, "Spot the Slop": https://www.mania.design/blog/spot-the-slop-a-ui-designers-guide-to-fixing-ai-defaults/
- 925 Studios tells: https://www.925studios.co/blog/ai-slop-design-tells ; Designpixil: https://designpixil.com/blog/ai-slop-design
- muris11 anti-ai-slop (P0-P6 taxonomy; purpose and convergence tests) + motion skill: https://github.com/muris11/anti-ai-slop ; https://raw.githubusercontent.com/muris11/anti-ai-slop/main/skills/antislop-motion/SKILL.md
- Hallmark (Nutlope, Together AI): https://github.com/nutlope/hallmark ; gates.md, craft.md, microinteractions.md under https://raw.githubusercontent.com/nutlope/hallmark/main/skills/hallmark/references/
- Anthropic frontend-design skill (via secondary summary): https://claude-blog.setec.rs/blog/frontend-design-skills-fighting-ai-slop (original: claude.com/blog/improving-frontend-design-through-skills, 2025-11-12; not read directly)
- UI Motion Prompts: https://uimotionprompts.com/blog/how-to-fix-ai-slop-website (vendor; sells a product)
- Emil Kowalski animation standards: https://github.com/emilkowalski/skills/blob/main/skills/review-animations/STANDARDS.md
- NN/g animation duration: https://www.nngroup.com/articles/animation-duration/ ; Val Head: https://valhead.com/2016/05/05/how-fast-should-your-ui-animations-be/
- PHANTOMTONYT kinetic-typography skill: https://raw.githubusercontent.com/PHANTOMTONYT/motion-design-skills/main/kinetic-typography/SKILL.md
- EasyVids kinetic typography and Hormozi-caption guides: https://easyvids.io/en/blog/article/typographie-cinetique/ ; https://easyvids.io/en/blog/article/sous-titres-style-hormozi/
- Writepanda Hormozi measurement (13-video, 4-creator study; single source): https://www.writepanda.ai/blog/hormozi-style-shorts-editing/ ; Montage: https://montage.app/blog/hormozi-style-editing ; Kreateflo: https://kreateflo.com/blog/when-to-use-one-word-captions-vs-multi-line-captions-1
- Shortzly pacing: https://shortzly.com/blog/short-form-video-pacing-editing-guide ; Vortex Xcel mistakes: https://vortexxcel.com/common-video-editing-mistakes/ (vendor)
- Inside Editors transitions: https://insideeditors.com/video-editing-transitions/ ; Olaf Motion tips: https://olafmotion.com/tips/motion-design-tips-guide/ (template seller, but practical) ; TryDemotion: https://trydemotion.com/blog/mastering-motion-timing
- YouTube transcripts obtained with yt-dlp: 9DhC0QYij5I (Nowack Design, "5 Tips I Wish I Knew Before I Started Motion Design"); YHN_auJU9Rs ("Mistakes I made learning motion design", creator not identified in transcript); FZS0olGLPIw (transitions video, sponsored by Happy Editing); HpVtzOtaHlg (MotionXP, "After Effects Easing...like a pro")
- BBC subtitle guidelines: https://www.bbc.co.uk/accessibility/forproducts/guides/subtitles/ ; Clevercast summary: https://www.clevercast.com/bbc-subtitling-guidelines/ ; Netflix cps via https://meetwave.io/blog/subtitle-reading-speed (search snippet)
- Safe zones: https://clipzi.app/en/blog/shorts-tiktok-reels-safe-zones ; https://smarttoolverse.com/tools/social-media-safe-zone-tool (snippet) ; https://www.melliusai.com/video-safe-margins (snippet)
- Loudness: https://valmera.io/tools/audio-loudness-targets ; https://audio.rswaver.com/blog/youtube-loudness-standards.html ; https://www.audio2time.com/audio-loudness-standards/ (snippets); ducking: freeaudiolab, zellahq (snippets)
- Remotion: https://www.remotion.dev/docs/flickering ; https://www.remotion.dev/docs/ai/skills ; Rescroll: https://www.rescroll.ai/blog/claude-code-remotion-motion-graphics-2026 (vendor with a competing product) ; Claude Remotion skill: https://github.com/haidrrrry/claude-remotion-skill/blob/main/README.md ; eesel review of Claude Motion: https://www.eesel.ai/blog/claude-motion-review
- AI video tells: https://prompt-architects.com/blog/30-why-ai-videos-look-generic (vendor; "solved tells" claim is single-source)
- HN threads on AI video tools: Golpo https://news.ycombinator.com/item?id=44891090 ; Mosaic https://news.ycombinator.com/item?id=45980760

Seen only as search titles/snippets (page not opened or blocked):
- Reddit: r/editors "overused editing technique that screams amateur", r/videography "useless transitions", r/MotionDesign "what are people saying about AI motion graphics" (blocked, 403)
- Artgideon animation mistakes (403); YouTube "Why Your After Effects Animations Look Cheap", "Stop Using These 3 Video Transitions" (transcripts rate-limited)
- Articles on AI editors auto-adding zoom effects; banding/compression guides

Rejected: frameandfocal.com "Five Overused Video Effects" (apparent fabricated statistics).

## Known gaps (suggested follow-up)
- No direct quotes from senior studio voices (Buck, Gunner, Animade, ordinary folk, Motionographer essays). A dedicated pass with browser tooling on motionographer.com and studio journals, or a logged-in Reddit/X session, would fill this.
- Numbers for video-specific timing (entrance/exit/hold) come from two AI-video-tooling guides that agree with each other; they should be validated against a handful of frame-counted pro reels (count frames on reference pieces).
- SFX restraint and music-sync rules lack authoritative sources; currently judgement rules.
- Whether specific effect families (light leaks, lens flares, bevel/extrude) are read as cheap by professionals is under-evidenced; kept as "default off, motivate if used".
