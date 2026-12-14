#!/usr/bin/env python3
"""
caption_fa.py - Persian Instagram Reels/feed caption linter.

Enforces brand/caption-playbook.md mechanically:
- Prints the visible Reels preview (~40 chars before «… more») in a box.
- Checks opening rules, hook repetition, single ask, series signature, emoji,
  hashtags, URLs, banned hype words, ZWNJ spacing, Persian digits, ellipsis,
  Arabic ي/ك, and required search phrases.
- Exits 1 on any FAIL, 0 otherwise.
"""

import argparse
import difflib
import json
import os
import re
import sys
import textwrap

LIMIT = 2200
REELS_TRUNCATE = 40
MAX_FIRST_LINE_SOFT = 55
MIN_HASHTAGS = 3
MAX_HASHTAGS = 5
MAX_EMOJI = 2

BANNED_HASHTAGS = {
    "#explore",
    "#viral",
    "#fyp",
    "#foryou",
    "#explorepage",
    "#foryoupage",
    "#اکسپلور",
    "#وایرال",
}

EMOJI_BASE = (
    r"[\U0001F300-\U0001FAFF\U00002600-\U000027BF\U0001F1E6-\U0001F1FF"
    r"\u231A-\u231B\u23E9-\u23F3\u23F8-\u23FA\u25AA-\u25AB\u25B6\u25C0"
    r"\u25FB-\u25FE\u2934-\u2935\u2B05-\u2B07\u2B1B-\u2B1C\u2B50\u2B55"
    r"\u3030\u303D\u3297\u3299]"
)
EMOJI_RE = re.compile(
    rf"{EMOJI_BASE}\uFE0F?[\U0001F3FB-\U0001F3FF]?"
    rf"(?:\u200D{EMOJI_BASE}\uFE0F?[\U0001F3FB-\U0001F3FF]?)*"
)

HASHTAG_RE = re.compile(r"(?:^|\s)(#[\u0600-\u06FF\u200cA-Za-z0-9_]+)")
MENTION_RE = re.compile(r"(?:^|\s)(@[A-Za-z0-9_.]+)")
URL_RE = re.compile(
    r"https?://\S+|\bwww\.\S+|\bt\.me/\S+|"
    r"\b[a-zA-Z0-9-]+(?:\.[a-zA-Z0-9-]+)*\."
    r"(?:com|co|io|net|org|ai|app|ir|me|dev|gg|ly|link|xyz)(?:/\S*)?\b",
    re.IGNORECASE,
)

GREETING_RE = re.compile(
    r"^(?:سلام(?:\s+(?:دوستان|بچه‌ها|بچه\u200cها|رفقا|عزیزان|همراهان|همگی))?(?=[\s،,!.:؟؛\-]|$)"
    r"|درود(?=[\s،,!.:؟؛\-]|$)"
    r"|خوش\s+اومدید|خوش\s+آمدید"
    r"|صبح\s+بخیر|عصر\s+بخیر|شب\s+بخیر"
    r"|چطورید|حالتون\s+چطوره"
    r"|حتما\s+ببینید|حتماً\s+ببینید"
    r"|باورتون\s+نمی[‌\s]?شه"
    r"|(?:hello|hey\s+guys|hi\s+everyone)(?=\b))",
    re.IGNORECASE,
)

HYPE_PATTERNS = [
    ("انقلابی", re.compile(r"(?<![\u0600-\u06FF])انقلابی(?![\u0600-\u06FF])")),
    ("باورنکردنی", re.compile(r"باور[\s\u200c]*نکردنی")),
    ("فوق‌العاده", re.compile(r"فوق[\s\u200c]*العاده")),
    ("بی‌نظیر", re.compile(r"بی[\s\u200c]*نظیر")),
    ("تا آخر ببین", re.compile(r"تا\s+آخر\s+ببین(?:ید|ین)?")),
]

ASK_PATTERNS = [
    (
        "comment",
        re.compile(
            r"(?:بنویس(?:ید|ین)?|کامنت\s*(?:بذار|بگذار|کن|بده)(?:ید|ین)?|"
            r"تایپ\s*کن(?:ید|ین)?|"
            r"(?:توی?|زیر)\s*(?:کامنت(?:‌ها|ها|ا)?|همین\s*پست).*?(?:بنویس|بگو|بگید|کامنت)|"
            r'\bcomment\s+(?:the\s+word\s+|")?[A-Za-z0-9]{2,}\b)',
            re.IGNORECASE,
        ),
    ),
    (
        "save",
        re.compile(
            r"(?:سیو(?:ش)?\s*کن(?:ید|ین)?|ذخیره(?:‌?ش)?\s*کن(?:ید|ین)?|\bsave\s+(?:this|it)\b)",
            re.IGNORECASE,
        ),
    ),
    (
        "dm",
        re.compile(
            r"(?:دایرکت\s*(?:بده|بدید|بدین|بفرست|بفرستید|کن|کنید|بزن|بزنید)|"
            r"بیا(?:یید|ین)?\s*دایرکت|پیام\s*(?:بده|بدید|بدین)|پی‌?ام\s*(?:بده|بدید)|"
            r"\b(?:dm|message)\s+me\b)",
            re.IGNORECASE,
        ),
    ),
    (
        "share",
        re.compile(
            r"(?:بفرست(?:ید|ین)?\s*(?:برای|واسه)|ارسال\s*کن(?:ید|ین)?\s*(?:برای|واسه)|"
            r"شیر\s*کن(?:ید|ین)?|تگ\s*کن(?:ید|ین)?|منشن\s*کن(?:ید|ین)?|"
            r"\b(?:share\s+(?:this|it)|tag\s+a\s+friend)\b)",
            re.IGNORECASE,
        ),
    ),
    (
        "follow",
        re.compile(
            r"(?:فالو(?:م)?\s*کن(?:ید|ین)?|دنبال\s*کن(?:ید|ین)?|\bfollow\s+(?:me|for)\b)",
            re.IGNORECASE,
        ),
    ),
    (
        "bio_link",
        re.compile(r"(?:لینک\s*(?:توی?|در)?\s*بیو|\blink\s+in\s+(?:my\s+)?bio\b)", re.IGNORECASE),
    ),
]
KEYWORD_SEND_RE = re.compile(r"«[^»]+»\s*رو\s*(?:بفرست(?:ید|ین)?|بنویس(?:ید|ین)?|کامنت)")

SERIES_PREFIX_RE = re.compile(r"^پرونده‌ی\s+[۰-۹0-9]+\s+از\s+«")

ZWNJ_STRAY_RE = re.compile(r"(\u200c[ \t]+|[ \t]+\u200c|^\u200c|\u200c$)")
ZWNJ_MI_RE = re.compile(r"(?<![\u0600-\u06FF\u200c])(ن?می)[ \t]+([\u0600-\u06FF]{2,})")
ZWNJ_MI_SKIP = {"و", "یا", "که", "در", "به", "از", "با", "رو", "را", "هم", "تو", "تا"}
ZWNJ_EZAFE_RE = re.compile(r"([\u0600-\u06FF]{2,})[ \t]+ی(?![\u0600-\u06FF\u200c])")
ZWNJ_PLURAL_RE = re.compile(
    r"([\u0600-\u06FF]{2,})[ \t]+(ها(?:ی|یی|یم|یت|یش|یشان|شون|ش|م|ت|مون|تون)?)(?![\u0600-\u06FF\u200c])"
)
ZWNJ_PLURAL_SKIP = {"و", "یا", "که", "نه", "بله", "آره", "چی"}
ZWNJ_TARIN_RE = re.compile(r"([\u0600-\u06FF]{2,})[ \t]+(ترین)(?![\u0600-\u06FF\u200c])")
ZWNJ_COMPOUND_RE = re.compile(
    r"(?<![\u0600-\u06FF\u200c])("
    r"هیچ[ \t]+(?:کس|وقت|جا|کدوم|کدام)|"
    r"راه[ \t]+اندازی|"
    r"برنامه[ \t]+نویسی"
    r")(?![\u0600-\u06FF\u200c])"
)

PERSIAN_CHAR_RE = re.compile(r"[\u0600-\u06FF]")
LATIN_NUM_RE = re.compile(r"(?<![A-Za-z0-9_.\-/])([0-9]+(?:[.,][0-9]+)?)(?![A-Za-z0-9_.\-/])")
ARABIC_INDIC_NUM_RE = re.compile(r"[\u0660-\u0669]+")
CODE_SPAN_RE = re.compile(r"`[^`]*`")
PERSIAN_DIGITS_MAP = str.maketrans("0123456789\u0660\u0661\u0662\u0663\u0664\u0665\u0666\u0667\u0668\u0669", "۰۱۲۳۴۵۶۷۸۹۰۱۲۳۴۵۶۷۸۹")


def normalize_fa(s):
    """Normalize Arabic ي/ك to Persian ی/ک."""
    return s.replace("\u064a", "ی").replace("\u0643", "ک")


def normalize_for_hook(s):
    """Normalize text for comparing line 1 against the video hook."""
    s = normalize_fa(s).lower().replace("\u200c", "")
    s = re.sub(r"[«»\"'`.,!?؟،؛:…\-—·()\[\]{}]", " ", s)
    return " ".join(s.split())


def to_persian_digits(s):
    return s.translate(PERSIAN_DIGITS_MAP)


def mask_code_spans(line):
    return CODE_SPAN_RE.sub(lambda m: " " * len(m.group(0)), line)


def visible_window(text, cut):
    """What Reels/feed shows before '... more'."""
    flat = text.strip()
    return flat if len(flat) <= cut else flat[:cut]


def render_box(window, truncated, cut, out=sys.stdout):
    width = max(46, cut + 4)
    print(f"\n  REELS PREVIEW (first {cut} chars before «… more»)", file=out)
    print("  +" + "-" * (width + 2) + "+", file=out)
    lines = []
    for raw in window.split("\n"):
        lines.extend(textwrap.wrap(raw, width) or [""])
    for line in lines[:8]:
        print(f"  | {line:<{width}} |", file=out)
    tail = "«… more»" if truncated else "(whole caption fits)"
    dashes = max(1, width + 2 - len(tail) - 2)
    print("  +" + "-" * dashes + f" {tail} " + "+", file=out)


def _is_pure_hashtag_line(line):
    s = line.strip()
    if not s:
        return False
    rem = HASHTAG_RE.sub("", s).strip()
    return rem == ""


def analyse(text, *, cut=REELS_TRUNCATE, hook=None, series=None, keywords=None):
    stripped = text.strip()
    chars = len(stripped)
    lines = stripped.split("\n") if stripped else [""]
    last_line_no = len(lines)
    window = visible_window(stripped, cut)
    truncated = chars > cut
    first_line = lines[0].strip() if lines else ""

    checks = []

    def add(name, status, detail, line_nums=None, hint=""):
        checks.append({
            "check": name,
            "status": status,
            "detail": detail,
            "lines": sorted(set(line_nums)) if line_nums else [],
            "hint": hint,
        })

    # 1. LENGTH
    if chars > LIMIT:
        add("LENGTH", "FAIL", f"{chars} / {LIMIT} chars ({chars - LIMIT} over)",
            [last_line_no], f"Trim {chars - LIMIT} character(s) to stay within Instagram's {LIMIT}-char limit.")
    else:
        add("LENGTH", "PASS", f"{chars} / {LIMIT} chars")

    # 2. FIRST_LINE
    if not first_line:
        add("FIRST_LINE", "FAIL", "line 1 is blank",
            [1], "Open line 1 with a concrete hook/cliff (<= 40 chars).")
    elif len(first_line) > MAX_FIRST_LINE_SOFT:
        add("FIRST_LINE", "WARN", f"{len(first_line)} chars (Reels cuts around ~{cut})",
            [1], f"Shorten line 1 toward ~{cut} chars so the cliff lands before «… more».")
    else:
        add("FIRST_LINE", "PASS", f"{len(first_line)} chars (preview window {cut})")

    # 3. HOOK_REPEAT
    if hook is not None and hook.strip():
        n_first = normalize_for_hook(first_line)
        n_hook = normalize_for_hook(hook)
        sim = difflib.SequenceMatcher(None, n_first, n_hook).ratio()
        hook_tokens = set(n_hook.split())
        first_tokens = set(n_first.split())
        overlap = (len(hook_tokens & first_tokens) / len(hook_tokens)) if len(hook_tokens) >= 3 else 0.0
        shorter_len = min(len(n_first), len(n_hook))
        contained = shorter_len >= 12 and (n_first in n_hook or n_hook in n_first)
        if n_first == n_hook or contained or sim >= 0.75 or overlap >= 0.75:
            add("HOOK_REPEAT", "FAIL", f"line 1 repeats the video hook (similarity {sim:.0%})",
                [1], "Line 1 repeats the video hook. Open with a new behind-the-scenes fact, confession, number, or episode label.")
        else:
            add("HOOK_REPEAT", "PASS", "line 1 is distinct from the video hook")

    # 4. OPENING
    norm_first = normalize_fa(first_line)
    opener_clean = norm_first.lstrip("«»\"'()[] ")
    if first_line.startswith("#") or first_line.startswith("@"):
        add("OPENING", "FAIL", "starts with a hashtag or mention",
            [1], "Move hashtags/mentions to the bottom; open line 1 with plain text.")
    elif EMOJI_RE.match(first_line):
        add("OPENING", "FAIL", "starts with an emoji",
            [1], "Remove the leading emoji; open line 1 with plain text.")
    elif GREETING_RE.match(opener_clean):
        add("OPENING", "FAIL", "starts with a greeting or filler opener",
            [1], "Drop the greeting/hype opener; start directly with a concrete cliff.")
    else:
        add("OPENING", "PASS", "clean opening (no greeting, hashtag, or leading emoji)")

    # 5. ONE_ASK
    detected_asks = []
    last_body_line = 1
    for idx, raw_line in enumerate(lines, start=1):
        s_line = normalize_fa(raw_line.strip())
        if not s_line or _is_pure_hashtag_line(s_line):
            continue
        if SERIES_PREFIX_RE.match(s_line):
            continue
        last_body_line = idx
        line_cats = []
        for cat, pat in ASK_PATTERNS:
            if pat.search(s_line):
                line_cats.append(cat)
        if "comment" not in line_cats and "dm" not in line_cats and "share" not in line_cats:
            m_kw = KEYWORD_SEND_RE.search(s_line)
            if m_kw:
                line_cats.append("dm" if "بفرست" in m_kw.group(0) else "comment")
        for cat in line_cats:
            detected_asks.append((idx, cat))

    ask_count = len(detected_asks)
    if ask_count == 1:
        add("ONE_ASK", "PASS", f"1 ask ({detected_asks[0][1]} on line {detected_asks[0][0]})")
    elif ask_count == 0:
        add("ONE_ASK", "FAIL", "0 asks found",
            [last_body_line], "Add exactly one ask, e.g. «زیر همین پست بنویس «اداره» ...».")
    else:
        ask_desc = ", ".join(f"{cat}@L{ln}" for ln, cat in detected_asks)
        add("ONE_ASK", "FAIL", f"{ask_count} asks found ({ask_desc})",
            [ln for ln, _ in detected_asks],
            f"Found {ask_count} asks ({ask_desc}); keep only one ask per caption.")

    # 6. SERIES_SIGNATURE
    first_hashtag_line = None
    last_non_tag_line = last_line_no
    for idx, raw_line in enumerate(lines, start=1):
        if _is_pure_hashtag_line(raw_line):
            if first_hashtag_line is None:
                first_hashtag_line = idx
        elif raw_line.strip():
            last_non_tag_line = idx

    if series is not None:
        series_name = normalize_fa(series.strip()) or "اداره"
        sig_re = re.compile(rf"^پرونده‌ی\s+[۰-۹]{{2,}}\s+از\s+«{re.escape(series_name)}»")
        sig_lines = [idx for idx, raw in enumerate(lines, start=1) if sig_re.match(normalize_fa(raw.strip()))]
        if not sig_lines:
            add("SERIES_SIGNATURE", "FAIL", f"missing «پرونده‌ی ۰X از «{series_name}»» line",
                [last_non_tag_line],
                f"Add series signature before hashtags: «پرونده‌ی ۰X از «{series_name}» · قسمت بعد: <عنوان>».")
        elif first_hashtag_line is not None and sig_lines[0] > first_hashtag_line:
            add("SERIES_SIGNATURE", "WARN", f"series signature on line {sig_lines[0]} is after hashtags",
                sig_lines, "Move the series signature line above the hashtags.")
        else:
            add("SERIES_SIGNATURE", "PASS", f"series «{series_name}» signature present on line {sig_lines[0]}")

    # 7. EMOJI
    emoji_hits = []
    emoji_lines = []
    for idx, raw_line in enumerate(lines, start=1):
        found_em = EMOJI_RE.findall(raw_line)
        if found_em:
            emoji_hits.extend(found_em)
            emoji_lines.append(idx)
    if len(emoji_hits) > MAX_EMOJI:
        add("EMOJI", "FAIL", f"{len(emoji_hits)} emoji (max {MAX_EMOJI}): {' '.join(emoji_hits)}",
            emoji_lines, f"Remove {len(emoji_hits) - MAX_EMOJI} emoji; keep at most {MAX_EMOJI} as punctuation.")
    else:
        add("EMOJI", "PASS", f"{len(emoji_hits)} / {MAX_EMOJI} emoji")

    # 8. HASHTAGS & BANNED_HASHTAGS
    all_tags = []
    tag_lines = []
    banned_hits = []
    banned_lines = []
    for idx, raw_line in enumerate(lines, start=1):
        for tag in HASHTAG_RE.findall(raw_line):
            all_tags.append(tag)
            tag_lines.append(idx)
            if normalize_fa(tag.lower()) in BANNED_HASHTAGS:
                banned_hits.append(tag)
                banned_lines.append(idx)

    if len(all_tags) < MIN_HASHTAGS or len(all_tags) > MAX_HASHTAGS:
        add("HASHTAGS", "FAIL", f"{len(all_tags)} hashtag(s) (need {MIN_HASHTAGS}-{MAX_HASHTAGS})",
            tag_lines or [last_line_no],
            f"Use {MIN_HASHTAGS} to {MAX_HASHTAGS} specific topic hashtags on the last line.")
    else:
        add("HASHTAGS", "PASS", f"{len(all_tags)} hashtag(s): {' '.join(all_tags)}")

    if banned_hits:
        add("BANNED_HASHTAGS", "FAIL", f"banned generic hashtag(s): {', '.join(banned_hits)}",
            banned_lines, f"Remove banned hashtag(s) ({', '.join(banned_hits)}); use specific topic tags.")
    else:
        add("BANNED_HASHTAGS", "PASS", "no banned generic hashtags")

    # 9. NO_URL
    url_hits = []
    url_lines = []
    for idx, raw_line in enumerate(lines, start=1):
        found_urls = URL_RE.findall(raw_line)
        if found_urls:
            url_hits.extend(found_urls)
            url_lines.append(idx)
    if url_hits:
        add("NO_URL", "FAIL", f"URL(s) found: {', '.join(url_hits)}",
            url_lines, "Remove URLs from the caption body; link goes in bio or DM.")
    else:
        add("NO_URL", "PASS", "no URLs in caption")

    # 10. BANNED_HYPE
    hype_hits = []
    hype_lines = []
    for idx, raw_line in enumerate(lines, start=1):
        n_line = normalize_fa(raw_line)
        for label, pat in HYPE_PATTERNS:
            if pat.search(n_line):
                hype_hits.append(label)
                hype_lines.append(idx)
    if hype_hits:
        uniq_hype = list(dict.fromkeys(hype_hits))
        add("BANNED_HYPE", "FAIL", f"banned hype phrase(s): {', '.join(uniq_hype)}",
            hype_lines, f"Remove hype phrase(s) ({', '.join(uniq_hype)}); replace with concrete deadpan facts.")
    else:
        add("BANNED_HYPE", "PASS", "no banned hype words")

    # 11. ZWNJ
    zwnj_issues = []
    zwnj_lines = []
    for idx, raw_line in enumerate(lines, start=1):
        masked = mask_code_spans(raw_line)
        if ZWNJ_STRAY_RE.search(masked):
            zwnj_issues.append("ZWNJ next to space/boundary")
            zwnj_lines.append(idx)
        for m in ZWNJ_MI_RE.finditer(masked):
            prefix, word = m.group(1), m.group(2)
            if word not in ZWNJ_MI_SKIP:
                zwnj_issues.append(f"«{prefix} {word}» -> «{prefix}\u200c{word}»")
                zwnj_lines.append(idx)
        for m in ZWNJ_EZAFE_RE.finditer(masked):
            stem = m.group(1)
            zwnj_issues.append(f"«{stem} ی» -> «{stem}\u200cی»")
            zwnj_lines.append(idx)
        for m in ZWNJ_PLURAL_RE.finditer(masked):
            stem, suf = m.group(1), m.group(2)
            if stem not in ZWNJ_PLURAL_SKIP:
                zwnj_issues.append(f"«{stem} {suf}» -> «{stem}\u200c{suf}»")
                zwnj_lines.append(idx)
        for m in ZWNJ_TARIN_RE.finditer(masked):
            stem, suf = m.group(1), m.group(2)
            zwnj_issues.append(f"«{stem} {suf}» -> «{stem}\u200c{suf}»")
            zwnj_lines.append(idx)
        for m in ZWNJ_COMPOUND_RE.finditer(masked):
            phrase = m.group(1)
            fixed = re.sub(r"[ \t]+", "\u200c", phrase)
            zwnj_issues.append(f"«{phrase}» -> «{fixed}»")
            zwnj_lines.append(idx)

    if zwnj_issues:
        uniq_z = list(dict.fromkeys(zwnj_issues))
        add("ZWNJ", "FAIL", f"{len(zwnj_issues)} ZWNJ error(s)",
            zwnj_lines, "Fix ZWNJ: " + "; ".join(uniq_z[:5]))
    else:
        add("ZWNJ", "PASS", "no ZWNJ spacing errors")

    # 12. PERSIAN_DIGITS
    digit_hits = []
    digit_lines = []
    for idx, raw_line in enumerate(lines, start=1):
        masked = mask_code_spans(raw_line)
        masked = URL_RE.sub(lambda m: " " * len(m.group(0)), masked)
        masked = HASHTAG_RE.sub(lambda m: " " * len(m.group(0)), masked)
        masked = MENTION_RE.sub(lambda m: " " * len(m.group(0)), masked)
        if not PERSIAN_CHAR_RE.search(masked):
            continue
        for m in ARABIC_INDIC_NUM_RE.finditer(masked):
            num = m.group(0)
            digit_hits.append(f"{num} -> {to_persian_digits(num)}")
            digit_lines.append(idx)
        for m in LATIN_NUM_RE.finditer(masked):
            num = m.group(1)
            before = masked[:m.start(1)]
            after = masked[m.end(1):]
            after_latin_word = bool(re.search(r"[A-Za-z][A-Za-z0-9_-]*[ \t]+$", before))
            followed_by_persian = bool(re.match(r"^[ \t]+[\u0600-\u06FF]", after))
            if after_latin_word and ("." in num or not followed_by_persian):
                continue
            digit_hits.append(f"{num} -> {to_persian_digits(num)}")
            digit_lines.append(idx)

    if digit_hits:
        uniq_d = list(dict.fromkeys(digit_hits))
        add("PERSIAN_DIGITS", "FAIL", f"non-Persian digit(s) in Persian sentence: {', '.join(uniq_d[:5])}",
            digit_lines, f"Use Persian digits in Persian text: {', '.join(uniq_d[:5])}.")
    else:
        add("PERSIAN_DIGITS", "PASS", "digits follow Persian typography rules")

    # 13. ELLIPSIS
    ell_lines = []
    for idx, raw_line in enumerate(lines, start=1):
        if re.search(r"\.{3,}", mask_code_spans(raw_line)):
            ell_lines.append(idx)
    if ell_lines:
        add("ELLIPSIS", "FAIL", "ASCII «...» found",
            ell_lines, "Replace «...» with the single ellipsis character «…» (U+2026).")
    else:
        add("ELLIPSIS", "PASS", "uses «…» (no ASCII ...)")

    # 14. ARABIC_CHARS
    ar_lines = []
    ar_found = []
    for idx, raw_line in enumerate(lines, start=1):
        bad = re.findall(r"[\u064a\u0643]", raw_line)
        if bad:
            ar_lines.append(idx)
            ar_found.extend(bad)
    if ar_lines:
        chars_label = "/".join(sorted(set(ar_found)))
        add("ARABIC_CHARS", "FAIL", f"Arabic character(s) found ({chars_label})",
            ar_lines, "Replace Arabic ي/ك with Persian ی/ک.")
    else:
        add("ARABIC_CHARS", "PASS", "all ی/ک characters are Persian")

    # 15. KEYWORDS
    kw_list = [k.strip() for k in (keywords or []) if k.strip()]
    if kw_list:
        non_tag_lines = [HASHTAG_RE.sub(" ", normalize_fa(l)).lower() for l in lines]
        found_kw = []
        missing_kw = []
        for kw in kw_list:
            kw_norm = normalize_fa(kw).lower()
            hit_line = next((i for i, nl in enumerate(non_tag_lines, start=1) if kw_norm in nl), None)
            if hit_line is not None:
                found_kw.append(f"{kw}@L{hit_line}")
            else:
                missing_kw.append(kw)
        if missing_kw:
            add("KEYWORDS", "FAIL", f"missing search phrase(s): {', '.join(missing_kw)}",
                [last_body_line], f"Weave missing phrase(s) naturally into the body: {', '.join(missing_kw)}.")
        else:
            add("KEYWORDS", "PASS", f"all {len(kw_list)} phrase(s) present ({', '.join(found_kw)})")

    fails = sum(1 for c in checks if c["status"] == "FAIL")
    warns = sum(1 for c in checks if c["status"] == "WARN")
    verdict = "FAIL" if fails else ("WARN" if warns else "PASS")

    return {
        "characters": chars,
        "limit": LIMIT,
        "truncate_at": cut,
        "visible": window,
        "truncated": truncated,
        "first_line_chars": len(first_line),
        "hashtags": all_tags,
        "emoji": len(emoji_hits),
        "asks": detected_asks,
        "fails": fails,
        "warns": warns,
        "verdict": verdict,
        "checks": checks,
    }


def render(result, out=sys.stdout):
    head = (
        f"CAPTION_FA LINT  ·  {result['characters']} / {result['limit']} chars  ·  "
        f"{len(result['hashtags'])} hashtags  ·  {len(result['asks'])} ask(s)"
    )
    print("\n" + head, file=out)
    print("=" * max(len(head), 62), file=out)
    render_box(result["visible"], result["truncated"], result["truncate_at"], out=out)
    print("", file=out)
    for c in result["checks"]:
        loc = f" [line {','.join(map(str, c['lines']))}]" if c["lines"] else ""
        print(f"  {c['status']:<5} {c['check']:<17} {c['detail']}{loc}", file=out)
        if c["status"] in ("FAIL", "WARN") and c["hint"]:
            print(f"        hint: {c['hint']}", file=out)
    print("-" * max(len(head), 62), file=out)
    print(f"  VERDICT  {result['verdict']} ({result['fails']} fail, {result['warns']} warn)\n", file=out)


def _split_keywords(raw):
    if not raw:
        return []
    return [part.strip() for part in re.split(r"[,،]", raw) if part.strip()]


def main():
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")
    if hasattr(sys.stdin, "reconfigure"):
        sys.stdin.reconfigure(encoding="utf-8")

    ap = argparse.ArgumentParser(description="Lint a Persian Instagram caption against brand/caption-playbook.md.")
    ap.add_argument("input", nargs="?", default="-", help="caption file path, or - for stdin")
    ap.add_argument("--truncate", type=int, default=REELS_TRUNCATE,
                    help=f"characters shown before «… more» (default {REELS_TRUNCATE})")
    ap.add_argument("--hook", default=None, help="optional video hook text; line 1 must not repeat it")
    ap.add_argument("--series", nargs="?", const="اداره", default=None,
                    help="require series signature line «پرونده‌ی ۰X از «<name>»» (default name: اداره)")
    ap.add_argument("--keywords", default="", help="comma-separated required search phrases")
    ap.add_argument("--json", action="store_true", help="output JSON report")
    args = ap.parse_args()

    if (
        args.input == "-"
        and args.series not in (None, "اداره")
        and (os.path.exists(args.series) or args.series.endswith((".txt", ".md")))
    ):
        args.input = args.series
        args.series = "اداره"

    if args.input == "-":
        raw = sys.stdin.read()
    else:
        with open(args.input, encoding="utf-8") as fh:
            raw = fh.read()

    result = analyse(
        raw,
        cut=args.truncate,
        hook=args.hook,
        series=args.series,
        keywords=_split_keywords(args.keywords),
    )
    if args.json:
        print(json.dumps(result, indent=2, ensure_ascii=False))
    else:
        render(result)
    sys.exit(1 if result["fails"] > 0 else 0)


if __name__ == "__main__":
    main()
