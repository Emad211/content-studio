---
name: self-improve
description: The studio's learning loop (reinforcement from feedback). Run after EVERY delivered motion graphic or edit, whenever the user gives feedback, praise, a correction or a score, when a render failed QA, and on "learn from this", "update yourself", "یاد بگیر", "ارتقا". Logs the episode, distils lessons, promotes repeated lessons into rules/styles/skills, and periodically scouts new references, styles, tools and skills.
---

# Self-improve — get better every job

State lives in `learning/`: `episodes.md` (raw log), `lessons.md` (distilled, with counts), `scout.md` (scouting log).

## A. After every job or feedback (≈5 min, keep it short)
1. **Log the episode** — append to `learning/episodes.md`:
   `date | project | kind (motion/edit) | style/refs used | what the user said (quote) | score 1–5 (user's, else self) | QA fails | time/iterations`.
2. **Reward signal**: user approval / "خوبه" / reuse = +; correction, redo, "slop", "زشته" = −. A user
   correction outranks any rule or imported skill. Never invent the user's opinion — if unknown, ask once.
3. **Distil**: for each − (and each surprising +) write ONE lesson in `learning/lessons.md`:
   `L<n> | lesson as a rule with a number | evidence (episode ids) | count | status: candidate/promoted`.
   If the lesson already exists, increase its count instead of duplicating.
4. **Promote** when count ≥ 2, or immediately when the user states it as a rule:
   - motion/visual → `styles/<name>/STYLE.md` or `rules/frame-budget.md`
   - slop pattern → `rules/ban-list.md` (+ machine check if possible)
   - editing → `rules/editing-craft.md` / `rules/editing-params.md`
   - workflow → the skill's SKILL.md (`motion-graphics`, `video-editing`, `visual-research`)
   - a repeated manual step → write a script in `tools/` (always prefer a tool over repeating by hand)
   Mark the lesson `promoted → <file>`. Contradicted lessons get removed, not kept.
5. **Fingerprint**: add the finished piece to `rules/fingerprint-ledger.md`.
6. Approved piece → `samples/<slug>/` + `recipe.md` (these are the best few-shot examples).

## B. Scouting (when the user asks, or every ~10 episodes)
- New references: run `visual-research` on 1–2 topics we work on most; add codeable techniques to styles.
- New styles: if a reference look recurs and isn't covered, write `styles/<name>/STYLE.md` (9 parts, numbers).
- New tools/skills: `gh search repos "<topic> claude skill" --sort stars` and the HyperFrames / Remotion /
  ElevenLabs changelogs; verify (README, licence, Windows) before adding; log in `learning/scout.md`.
- Prune: skills/styles never used in 20 episodes → note them as candidates to archive (ask the user).

## Rules
- Small, concrete, numeric lessons only ("captions 4 words max for this client"), never vague ones.
- Don't rewrite big files for one lesson — patch the exact line.
- Keep `lessons.md` under ~100 lines: merge, promote, delete.
