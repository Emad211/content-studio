---
name: social-hooks
description: Build the hook (first 1-3 s) and retention structure of Reels, Shorts and YouTube educational/coding videos FROM THE TRANSCRIPT of footage the creator already recorded - pick or rearrange the strongest line to the front, crop/reorder frames, write the on-screen hook text, add re-hooks and a loop ending. Use for "make a hook", "هوک", "rearrange", "make it more engaging", "why do viewers drop", or any short-form edit.
---

# Social hooks — made from what was actually said

Numbers + confidence: `rules/social-rules.md`. Research: `references/research/social-editing.md`.
Prereq: `transcript.md` from `tools/transcribe.py` (word times), `cuts.json` from `tools/cut_plan.py`.

## 1. Find the hook candidates (read the transcript, don't guess)
List 5–8 candidate lines, each a **complete thought of 1.2–2.0 s (≈4–9 words)** that is one of:
| Type | Pattern | Coding example |
|---|---|---|
| Result first | show the outcome before the how | "This one line made my API 10× faster." |
| Bold claim | contrarian, specific | "You don't need Redux." |
| Curiosity gap | open loop closed later | "Most devs write this wrong." |
| Problem first | the pain the viewer has | "Your build is slow because of this." |
| Pattern interrupt | unexpected visual/sound/line | cut to the bug/crash first |
Use ONLY lines the creator really said (or a short on-screen text that is true). Never invent claims/numbers.
Score each 1–5: specific? creates a question? works muted (with text)? true to the content? Pick top 2–3 and show the user with timestamps.

## 2. Build it (edit the EDL, `tools/render_edl.py`)
- **Move the strongest line to frame 0** (cut it out of its original place only if it would repeat; a callback is fine).
- Hook segment 1.2–2.0 s, tightest framing (zoom 1.15–1.2), no greeting, no logo, no "hi guys".
- **On-screen hook text** within the first 1–2 s: ≤6 words, inside the safe box (`rules/instagram-spec.md`), lands in 0.2–0.3 s and stays.
- Immediately after the hook: **context in ≤5–10 s** (what we're doing), then the content. Cold open on the result/bug when it exists.
- Visual change every 2–4 s, never >6 s without an interrupt (cut, punch-in, insert, text, screen cut) — see social-rules.
- **Re-hook** at ~25–40 % of the video and before any long explanation ("but here's the catch…").
- **Loop/end**: end on a line that makes the first frame/hook feel like the continuation, or a one-line CTA (follow/save); no long outro, no fade.

## 3. Frames from elsewhere
To use a visually strong frame/shot as the opening (result on screen, the running app, the error): find it with the contact sheet (`tools/contact_sheet.py src --every 1`), cut 0.5–1.2 s, place first, keep the voice-over line over it (J-cut: audio of the hook line starts with that picture).

## 4. Check before delivering
- Mute test: do picture + text carry the hook? Sound-off pass on the contact sheet.
- First frame is the hook, not black/logo. First word ≤0.3 s after start (trim silence).
- Does the hook promise what the video delivers? (clickbait = drop-off + trust loss)
- Log the hook type used + the user's verdict in `learning/episodes.md` (self-improve).
