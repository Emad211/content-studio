# Social editing rules (Reels / Shorts / YouTube educational)

Source: `references/research/social-editing.md` (Haiku research, 2026-10-27). Confidence: **H** well supported, **M** several sources, **S** single source/vendor — verify with the creator's OWN retention curves (YouTube Studio / Instagram insights) and write what holds into `learning/lessons.md`.

| # | Rule | Conf |
|---|---|---|
| 1 | First frame already shows the hook or result: no logo, no greeting | H |
| 2 | Hook text on screen in the first 1–2 s; every hook must work muted | H |
| 3 | Spoken hook 1.2–2.0 s | S |
| 4 | Best hook types for tech: bold claim, result-first, curiosity gap | M |
| 5 | Strongest sentence first, then the normal intro; cold open on the result/bug; context line within 5–10 s | M |
| 6 | Visual change every 2–4 s; never > ~6 s without an interrupt (cut, zoom, insert, text, sound) | M |
| 7 | Cut pauses > 0.3 s (keep 0.3–0.5 s where it sets up a point); cut fillers and false starts | M |
| 8 | Punch-in 15–20 % at sentence breaks on key lines, ≤ once per ~10 s; two crop levels alternating | M |
| 9 | Inserts (diagram, meme, stock, result) 1–3 s after each explanatory beat | S |
| 10 | Length: Shorts 30–60 s; Reels 45–60 s (educational < 30 s underperforms); one idea per video | S/M |
| 11 | Loop ending: callback + visual/audio match into the first frame | S |
| 12 | Reels safe box at 1080×1920: follow `rules/instagram-spec.md` (gated by `node tools/ig_safe_check.mjs`) | H |
| 13 | Captions size & placement at 1080×1920: follow `rules/instagram-spec.md` (1–4 words, one style) | S/M |
| 14 | Screen recording: keep IDE font readable ON A PHONE (zoom into the code instead of shrinking the font) | M |
| 15 | Speed ramps: loading/long scrolls 1.5–4× (>4× reads as time-lapse); fast shortcuts 0.25–0.75×; **1× under narration**; type at ~60–70 % speed in tutorials | S |
| 16 | Facecam: for code-heavy content use full-screen code + small face bubble or split; for talk segments face full-screen | heuristic |
| 17 | Show the output after the code (payoff on screen) | S |
| 18 | Four passes: clean words → remove silence → punch-ins/inserts → captions-on/sound-off check | S |
| 19 | Design for saves/sends (DM shares) and replays on Instagram/Shorts | M |
| 20 | Benchmark (illustrative): Fireship ≈ 13 cuts/min, median shot ≈ 3 s, nothing held > 4 s | S |
| 21 | Drop-off is largest in the first 2–3 s: spend the polish there | M |

Our own measured references (Pinterest, `references/moodboards/`): median shot 1.5–2.5 s for reels-style motion pieces; hooks often are the strongest visual, not words.
