# Anti-slop ban list (v2, 2026-10-27)

Evidence: `references/research/anti-slop.md` (45 items, sourced + confidence tags), `references/research/craft-rules.md`,
and our own measured moodboards (`references/moodboards/*/NOTES.md`).

**The meta-rule:** slop is the *unmarked default* — a technique nobody chose. Any item below may be used
ONLY with a written one-sentence reason in the project's STATE.md ("purpose test"), and never as the
same default across unrelated projects ("convergence test"). FAIL = must fix. WARN = fix or justify.

## 1. Motion
| # | Banned | Instead | Sev |
|---|---|---|---|
| M1 | Linear easing on anything that starts/stops | Enter = decelerate `(0.05,0.7,0.1,1)`, exit = accelerate `(0.3,0,0.8,0.15)`; linear only for constant rotation, progress, line drawing | FAIL |
| M2 | One easing + one duration for everything | 2–4 curves (micro, enter, exit, reposition); duration scales with distance | WARN |
| M3 | Same reveal (fade / fade+rise+scale) on every element | Entrance vocabulary of 3–5 moves chosen by role; no move on >80 % of elements | WARN |
| M4 | Everything moves at once | Animate top-down by hierarchy; ≤3 elements moving at any frame (≤2 strong); stagger 3–6 frames, group total ≤0.5 s | WARN |
| M5 | Bounce / elastic / overshoot as a style | Overshoot ≤4–8 % and only on spatial moves of ONE element class; never on text you must read | WARN |
| M6 | Everything lands on the same frame | Overlap & follow-through: secondary parts settle 2–6 frames after the primary | WARN |
| M7 | Idle filler motion: floating, breathing, pulsing glows, wobbling blobs, `sin(frame)` loops | Stillness. A hold of 0.3–0.75 s before the payoff is a tool | WARN |
| M8 | Slow entrances, exits as slow as entrances, short holds | Text in 0.18–0.35 s (hero ≤0.8 s), exits ≤75 % of entrance, hold ≥ max(0.8 s, 0.3 s × words) | FAIL (hold) |
| M9 | Fast moves with no motion blur, or blur on everything | 180° shutter (1/(2·fps)) on fast moves only | WARN |
| M10 | Non-deterministic code motion: CSS transitions/keyframes, `Date.now()`, `setTimeout`, `Math.random()` | Everything = f(frame); seeded random | FAIL |
| M11 | Hand-typed frame numbers that drift from audio | Timing in seconds × fps from one timing module; cuts at `round(n·fps·60/BPM)`; captions from word timestamps | WARN |

## 2. Effects & the "template look"
| # | Banned | Instead | Sev |
|---|---|---|---|
| E1 | Decorative glitch, light leaks, film burns, lens flares, spin/zoom whoosh transitions | Only when the concept is literally about it (e.g. a VHS-era story) | WARN |
| E2 | Glow / bloom / neon, aurora & mesh gradients, floating blurred orbs, glassmorphism (`backdrop-filter`, zero-offset coloured shadows) | Flat colour, real light motivated by the scene (a beam that *reveals* something) | WARN |
| E3 | The "cinematic stack" by default: mesh gradient + grade + grain + vignette + Ken Burns on every still | Pick ONE texture if the style calls for it; Ken Burns on ≤ some stills, never all | WARN |
| E4 | Floating particles / dust / starfields as ambience; particles "for energy" at the end | Remove. If particles exist, they *are* the subject (e.g. data points) | FAIL |
| E5 | Drop shadows, bevel, emboss, extruded 3D text by default | Hard paper shadow / contact shadow only when the style is physical | WARN |
| E6 | Stock "code scrolling on blue screen", generic dark IDE screenshots, matrix rain for "tech" | Show systems: pipelines, connected devices, data flowing, real UI rebuilt in code | FAIL |

## 3. Typography
| # | Banned | Instead | Sev |
|---|---|---|---|
| T1 | Inter / Roboto / Open Sans / Poppins / Lato / system-ui as the display face; the model's "taste" picks (Space Grotesk, Instrument Serif, Geist, Syne, Fraunces) without a reason | A chosen pair from the brand or the art direction; variable fonts with real axes for kinetic work | WARN |
| T2 | More than 2 families (+1 mono), more than 3 weights | 1 display + 1 text (+ mono for code) | WARN |
| T3 | Accented-word reflex (one coloured/italic word in every headline) | Use emphasis only where meaning needs it; ONE emphasis device per piece | WARN |
| T4 | Tracked all-caps eyebrow labels and badge pills above every heading | Plain hierarchy by size/weight | WARN |
| T5 | Text too small, too long, or on screen too briefly | 1–4 words per card; ≤17 chars/s; card ≥0.5 s (≥0.8 s for groups); type as the visual = 50–80 % frame width | FAIL |
| T6 | Centre-everything lockups | One primary axis; left-aligned grids are the pro default in our refs | WARN |
| T7 | Letter-by-letter typewriter / per-letter tracking-in on everything | Reserve per-letter motion for 1–3 hero words | WARN |
| T8 | Fallback fonts, unloaded fonts at frame 0 | Fonts loaded and measured before render | FAIL |

## 4. Colour
| # | Banned | Instead | Sev |
|---|---|---|---|
| C1 | Purple/indigo→blue gradients ("vibe-code purple", Tailwind indigo/violet #6366f1 #8b5cf6 #7c3aed #4f46e5), cyan-on-dark gradients | Flat chosen hues. (A flat purple monochrome *chosen by the brand* is fine — seen in pro refs — the gradient default is not) | FAIL |
| C2 | Permanent dark mode, neon on black, grey text with weak contrast | Light or dark chosen per story; contrast ≥4.5:1 (≥3:1 large) | WARN |
| C3 | Rainbow, >1 accent, several emphasis mechanisms | One anchor hue family (40–80 % of pixels) + one accent; 2 colours per scene for kinetic type | FAIL |
| C4 | Pure #000 / #fff and untinted greys | Tinted neutrals (e.g. #121212, warm off-white) — but don't copy the anti-slop clichés #111111/#f4f1ea/#ff4d2e every time | WARN |
| C5 | Banding in dark gradients | Lift the ink or use flat fields (no dither/grain on Instagram deliverables — see `rules/instagram-spec.md`) | WARN |

## 5. Layout & content
| # | Banned | Instead | Sev |
|---|---|---|---|
| L1 | Three identical icon cards, bento grids, stat rows, 1-2-3 steps as the default layout | Layout archetype chosen for the story; vary across projects | WARN |
| L2 | Uniform radius/padding/shadow everywhere; coloured left-border stripe cards | Deliberate rhythm of sizes | WARN |
| L3 | Emoji as icons, props or caption decoration | Real icons/illustration in the piece's style | FAIL |
| L4 | Fake content: Lorem ipsum, Jane/John Doe, "Acme", invented metrics, "trusted by" strips, counters that count for no reason, fake dashboards, fake browser chrome | Real copy, real numbers with a source field, real UI | FAIL |
| L5 | Buzzword copy: seamless, robust, empower, supercharge, elevate, unlock, unleash, next-gen, game-changer, "Fast. Simple. Powerful." | Concrete claims in the owner's nouns | WARN |
| L6 | Key content in platform UI zones | 9:16 Reels safe box & UI zones: follow `rules/instagram-spec.md` (`node tools/ig_safe_check.mjs`); 16:9 inside 90 % (title-safe) | FAIL |
| L7 | Everything visible at once; dense diagrams with no pacing | Build information in beats; one focal point per frame (squint test) | WARN |

## 6. Transitions
| # | Banned | Instead | Sev |
|---|---|---|---|
| X1 | A transition effect between every shot (spin, zoom, glitch, whoosh wipe) | Hard cuts by default; non-cut transitions ≤5 % of cuts and ≤2 types per video | FAIL |
| X2 | Crossfade everything | Cut, match-cut, morph or wipe that means something; dissolves 12–24 frames only for time/mood | WARN |

## 7. Sound
| # | Banned | Instead | Sev |
|---|---|---|---|
| S1 | Whoosh on every move, meme SFX (vine boom) on every punch-in | Sparse SFX, each within ±2 frames of a visual event | WARN |
| S2 | Music louder than voice / not ducked | Music 12–18 dB under speech while speaking | WARN |
| S3 | Wrong loudness | Follow `rules/instagram-spec.md` (loudness & true peak) | FAIL |
| S4 | Hits and captions off the beat / late | Animation END lands on the stressed syllable (≤1 frame early, never >3 frames late) | FAIL |

## 8. Assets
| # | Banned | Instead | Sev |
|---|---|---|---|
| A1 | AI-generated imagery/video with continuity errors (hands, text, morphing objects) | Code-built visuals, real footage, or verified generations | FAIL |
| A2 | Stock-photo walls, generic stock people, tiny-head corporate characters | Real material, or a consistent illustrated system | WARN |
| A3 | Formulaic AI "explainer house styles" (whiteboard line art, Vox paper collage, outline strokes) as a default | Use only when the art direction calls for it, executed to its full rules | WARN |

## 9. Short-form editing
| # | Banned | Instead | Sev |
|---|---|---|---|
| V1 | Metronomic cuts every 0.5–1 s | Cut on idea boundaries; talking head median 2–5 s, variation coefficient ≥0.25; nothing unchanged >5 s (never >10 s) | WARN |
| V2 | Punch-in on every sentence, auto-zoom | 2 crop levels (10–20 % apart) alternating on semantic cuts; slow 2–4 % drift between cuts | WARN |
| V3 | Caption crimes: walls, 3+ lines, a different effect per card, emoji per card, unproofread names/numbers, single word every 200 ms | 1–4 words (median 3), ≤2 lines, ONE entrance effect, ONE accent, proofread against the script | FAIL |
| V4 | The 2021 clone look (all-caps caption walls + emoji + flames/arrows + SFX every second) | Clean, well-lit, well-captioned — stands out in 2026 feeds | WARN |
| V5 | Logo sting before the hook, dead air, long outro | Hook: first motion by frame 6, first claim by 1.0 s; one-sentence outro | WARN |
| V6 | Unmatched exposure/colour between shots | Match first, grade second | WARN |

## 10. Our own sameness (convergence control)
| # | Banned | Instead | Sev |
|---|---|---|---|
| G1 | Starting from model defaults | Written art direction BEFORE code: 3–5 keywords, 2–3 measured references, palette tokens, font pair, easing family | FAIL |
| G2 | Every video sharing one fingerprint | Log each finished piece in `rules/fingerprint-ledger.md`; next piece differs on ≥3 of 6 axes (hue, font pair, easing family, layout archetype, transition set, music energy) | WARN |
| G3 | Shipping unseen renders | Render stills + contact sheet, look, fix, re-render; a fresh-context review scores Philosophy, Hierarchy, Execution, Specificity, Restraint, Variety (1–5, <3 = revise) | FAIL |

Machine-checkable versions of these (47 checks: source, timeline, rendered frames, audio):
`references/research/anti-slop.md` section C.
