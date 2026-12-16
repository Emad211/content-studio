---
name: persian-reel-script
description: "Write, tighten or score a Persian Instagram reel script for @emad_builds_systems: beginner AI explainers, story reels, numbered teaching series (روز ۱ از ۱۰), the «اداره» series, confessions and announcements. Use when the user asks for a reel script, سناریو, متن ریل, a rewrite of a Persian script, or a series episode. Builds on studio-script, ig-reel and ig-caption, and adds Persian rules, the persian-reel-hooks catalogue and a Persian script linter (tools/script_lint_fa.py)."
---

# سناریوی ریل فارسی

Persian layer on top of `studio-script`. Rules: [references/playbook-fa.md](references/playbook-fa.md). Hooks: `persian-reel-hooks`. Numbered teaching series format: [references/harper-carroll-format.md](references/harper-carroll-format.md).

## Before writing

1. Read `brand/voice.md`. If it is empty, ask the user only for what this script needs (pace, the ask). Never invent numbers.
2. Read playbook sections 1 to 7, and the catalogue of `persian-reel-hooks`.
3. If the request names a series or a date, use that series' format and numbering.

## Write

1. Core message in 8 words or fewer, the viewer, and the false belief the reel breaks.
2. Pick the type (playbook section 2) and its beats. A numbered teaching series follows `harper-carroll-format.md`.
3. Write 3 hooks from 3 different families of `persian-reel-hooks`, one of them a story, unless the user asked for something else. Score each with the 5-point rubric (playbook section 4). Keep the best; 7/10 or more. The first sentence has no English or technical word except names everyone knows (ChatGPT, Claude, Gemini).
4. Stories: never present an invented story as something that happened to the creator or someone they know. Use «فرض کن…», an everyday scene the viewer has lived, a fixed and clearly fictional series character, or a real story with a source.
5. On-screen hook: 6 words or fewer, never the spoken hook word for word, one `*accent*` word. Note the first frame too.
6. Body: one sentence per line, an everyday example by line 3, a re-hook between 40% and 60%, the technical name only at the end as «اسم فنی‌ش …».
7. One ask, the last line. For reach to new people, the ask is a send to one specific person; for a series, «سؤال داشتی کامنت کن» and the next episode.
8. Visual notes by line number, apart from the spoken lines.
9. Every number comes from the user; anything else is `{{…}}` under «پر کن».

## Check

```
python3 -I tools/script_lint_fa.py <script.md> --target <seconds> --pace <wpm>
python3 -I tools/caption_fa.py <caption.txt> --hook "<spoken hook>"
```

Fix every FAIL before showing, or say why it stays (a numbered series opens with «خوش اومدی» on purpose). Look at every WARN. Then read it aloud in Tehran colloquial: human, calm or deadpan, light humor at most, never childish, no hype words, no «سلام دوستان».

## Output

Playbook section 9 template: header, on-screen hook, first frame, the ```script block, visual notes, other hooks with their type and score, a Score line with the real lint result, «پر کن», then a caption if asked.

## Limits

- `ig-reel/scripts/hookscore.py` is tuned for English; score Persian hooks by hand.
- The pace default (150 wpm) is an assumption until the user measures their own.
- The linter counts words, not syllables; lines with many long words run slower than it says.
