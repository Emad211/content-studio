# Caption playbook: @emad_builds_systems (Persian)

Owner brief (2026-11-27): the caption must be far more professional, something that holds a stranger. Use with the `ig-caption` skill: its shape and `caption.py` lint still apply. This file holds the Persian- and brand-specific rules.

## 1. What the viewer actually sees
- **On Reels, about 40 characters show before «… more».** Measured on post 5: «رییس اداره‌ی من گرون‌ترین کارمنده… و دست» = 40 characters. (125 is the feed, not Reels.)
- So line 1 has about 40 characters to make someone tap. Write those 40 first and judge them on their own.
- Post 5's line 1 repeated the video's own hook. A viewer who just heard it has no reason to tap. **The caption never repeats the video's hook.**

## 2. Line 1: a new cliff (≤ 40 characters)
Line 1 adds something the video did not say and stops mid-tension:
- A behind-the-scenes fact: «این ویدیو رو خودِ همین اداره ساخت.» (only if true)
- A confession: «یکی از این ۴۰ نفر رو عمداً خرابکار کردم.»
- A cost or number: «هزینه‌ی کل این شیفت شب: …» (a real number or nothing)
- The episode label, when it is a series: «پرونده‌ی ۰۲ · روز اولت توی اداره»

Never: a greeting, a hashtag, an emoji first, «سلام دوستان», «حتماً ببینید», «باورتون نمیشه».

## 3. Body: reward the tap
- 3-5 short paragraphs, at most 2 lines each, with an empty line between them.
- Content = what the video could not show: how it really works, one real number, one mistake.
- **Facts in the caption are true.** The fiction lives in the video («اداره», «اخراج»). The caption may wink at it, but it never states a made-up number as fact.
- Search phrases go inside normal sentences: «تیم چندایجنتی», «Claude Code», «Orca», «ایجنت هوش مصنوعی», «برنامه‌نویسی با هوش مصنوعی». Tool names stay in Latin script.

## 4. One ask, and it is a comment keyword
- Post 5 got 2,475 shares but only 103 comments. The tag ask turned into DMs and shares, not comments.
- Fix: one Persian keyword, said in the video AND in the caption: «زیر همین پست بنویس «اداره» تا فایل راه‌اندازی رو برات بفرستم.»
- Only promise what will really be sent (Telegram: t.me/Emad_Warehouse). One ask per caption, never two.

## 5. Series signature (branding)
Every episode of the «اداره» series ends the same way, before the hashtags:
```
پرونده‌ی ۰X از «اداره» · قسمت بعد: <title of next episode>
```
This line does three jobs: it brands the post, it promises the next one, and it makes people binge the grid.

## 6. Voice
- Deadpan. Spoken Tehran Persian, as if said to camera. Short sentences. Dry jokes, no hype.
- Office vocabulary carries the series: پرونده، بخشنامه، استخدام، اخراج، شیفت شب، کارت ساعت، آبدارخونه، امضا.
- Banned words: انقلابی، باورنکردنی، فوق‌العاده، بی‌نظیر، 🔥🔥🔥، «تا آخر ببین».
- Emoji: at most 2, used as punctuation (👇 to point at the ask). Never decoration.
- Hashtags: 3, specific, on the last line: #هوش_مصنوعی #claudecode plus one topic tag. Never #explore #viral.

## 7. Persian typography (lint by eye)
- Correct ZWNJ: «اداره‌ی»، «می‌کنه»، «کارمندا»، «هیچ‌کس». No plain space instead of ZWNJ, no ZWNJ before a space.
- Persian digits inside Persian sentences (۴۰). Latin digits only inside code, IDs or English names.
- «…» rather than «...»; Persian «،» and «؟».
- No URL in the caption body. The link lives in the bio.

## 8. Worked example: post 5 as it should have been
```
این اداره رو واقعاً دارم. فقط آدم توش نیست.

رییسش Claude Code ـه: کار رو می‌چینه، امضا می‌کنه، خودش دست به کد نمی‌زنه.
زیر دستش ایجنت‌های دیگه توی Orca هر کدوم یه پنجره دارن و هر کدوم یه شغل.

یه قانون هم روی دیوار هست: هیچ‌کس کار خودشو تأیید نمی‌کنه.
برای همین یه بازرس از یه مدل دیگه داریم، و یکی که کارش پیدا کردن خرابیه.

قسمت بعد درِ این اداره رو برات باز می‌کنم: چطور تیم چندایجنتی خودتو بسازی.
زیر همین پست بنویس «اداره» 👇 فایل راه‌اندازی رو برات می‌فرستم.

پرونده‌ی ۰۱ از «اداره» · قسمت بعد: اداره‌ی خودتو بساز
#هوش_مصنوعی #claudecode #ایجنت
```
Line 1 = 43 characters: a confession that makes the fiction real, and it is not the video's hook.

## 9. Checklist before handing the caption over
- [ ] The first 40 characters stand on their own and are not the video's hook
- [ ] Every fact is true; the fiction stays in the video
- [ ] One ask (keyword), also said in the video
- [ ] Series signature line
- [ ] ≤ 2 emoji, 3 hashtags, no URL
- [ ] ZWNJ and Persian digits checked
- [ ] `python .claude/skills/ig-caption/caption.py draft.txt --keywords "تیم چندایجنتی,Claude Code"` passes; then `/ig-human` judgement (its word lists are English, so use them for structure only)
