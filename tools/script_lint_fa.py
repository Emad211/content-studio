#!/usr/bin/env python3
"""
script_lint_fa.py - lint a spoken Persian Reel script before recording.

Checks the rules of .claude/skills/persian-reel-script/references/playbook-fa.md that a machine can check:
hook length and jargon, timing at your pace, line length, one ask, a re-hook,
a number early, talking to "you", banned openers and hype words, ZWNJ,
Arabic ي/ك and em dashes.

Input: a markdown file with a ```script block (spoken lines only, one per
line), or a plain text file with one spoken line per line. Lines starting
with '#' or '//' are ignored.

Usage
  python3 -I script_lint_fa.py script.md
  python3 -I script_lint_fa.py script.md --pace 150 --target 35 --allow ChatGPT,Claude
  python3 -I script_lint_fa.py script.md --json

Exit code 1 when any check FAILs, else 0. WARN does not fail.
This is a writing checklist, not a view predictor.
"""

import argparse
import json
import re
import sys

FA = r"؀-ۿ‌"
WORD_RE = re.compile(rf"[{FA}]+|[A-Za-z0-9][A-Za-z0-9.'+-]*|[۰-۹]+")
LATIN_WORD_RE = re.compile(r"[A-Za-z][A-Za-z0-9.'+-]*")
NUMBER_RE = re.compile(
    r"[0-9۰-۹]+|\b(?:یک|دو|سه|چهار|پنج|شش|هفت|هشت|نه|ده|بیست|سی|چهل|پنجاه|صد|هزار|میلیون|میلیارد|نصف|درصد)\b"
)

OPENERS = ["سلام", "دوستان", "بچه‌ها", "بچه ها", "توی این ویدیو", "تو این ویدیو",
           "امروز می‌خوام", "امروز میخوام", "می‌خوام بهتون", "قبل از اینکه شروع"]
HYPE = ["انقلابی", "باورنکردنی", "باور نکردنی", "فوق‌العاده", "بی‌نظیر", "تا آخر ببین",
        "حتماً ببینید", "باورتون نمیشه", "شگفت‌انگیز", "معجزه"]
# Words a complete beginner does not know. Allowed only near the end,
# as «اسم فنی‌ش». Extend with --jargon.
JARGON = ["پرامپت", "توکن", "مدل زبانی", "ایجنت", "الگوریتم", "دیتاست", "ترینینگ",
          "فاین‌تیون", "API", "LLM", "GPU", "prompt", "token", "agent", "worktree",
          "ورک‌تری", "ریپو", "ترمینال", "کامیت", "دیپلوی", "هالوسینیشن"]
YOU_MARKERS = ["تو", "بهت", "برات", "ازت", "باهات", "خودت", "تورو", "اگه", "یادته",
               "بفرست", "ببین", "بنویس", "بگو", "داری", "بلدی", "می‌دونی", "دیدی"]
YOU_RE = re.compile(r"\S+(?:ت|تون|ی)\b")
ASKS = {
    "send": ["بفرست", "بفرستش", "بفرستید"],
    "comment": ["کامنت", "بنویس", "بنویسید"],
    "follow": ["فالو", "دنبال کن"],
    "save": ["سیو", "ذخیره کن", "ذخیره‌ش کن"],
    "tag": ["تگ کن", "تگش کن"],
}
REHOOK = ["ولی", "اما", "قسمت سخت", "اینجاست", "نکته", "مشکل", "راستش", "ولی خب",
          "فقط یه چیز", "عجیبش", "بدتر"]
FALSE_CONTRAST = [r"نه\s+\S+.*بلکه", r"این نیست که", r"مسئله .* نیست"]


def words(line):
    return WORD_RE.findall(line)


def read_lines(path):
    text = sys.stdin.read() if path == "-" else open(path, encoding="utf-8").read()
    m = re.search(r"```script\s*\n(.*?)```", text, re.S)
    body = m.group(1) if m else text
    out = []
    for raw in body.splitlines():
        s = raw.strip()
        if not s or s.startswith("#") or s.startswith("//"):
            continue
        out.append(s)
    return out, text


def has_any(line, items):
    return [w for w in items if w in line]


def main():
    ap = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    ap.add_argument("input")
    ap.add_argument("--pace", type=float, default=150.0,
                    help="your spoken words per minute (measure it; default 150)")
    ap.add_argument("--target", type=float, default=0,
                    help="target length in seconds (0 = only report)")
    ap.add_argument("--allow", default="ChatGPT,Claude,Gemini,Orca,Claude Code",
                    help="comma-separated Latin names allowed in the hook")
    ap.add_argument("--jargon", default="", help="extra jargon, comma-separated")
    ap.add_argument("--json", action="store_true")
    a = ap.parse_args()

    lines, _ = read_lines(a.input)
    if not lines:
        print("no spoken lines found", file=sys.stderr)
        return 2
    allow = {x.strip().lower() for x in a.allow.split(",") if x.strip()}
    jargon = JARGON + [x.strip() for x in a.jargon.split(",") if x.strip()]
    sec_per_word = 60.0 / a.pace
    results = []

    def add(level, name, msg):
        results.append({"level": level, "check": name, "msg": msg})

    counts = [len(words(l)) for l in lines]
    total_w = sum(counts)
    total_s = total_w * sec_per_word
    hook = lines[0]
    hw = counts[0]

    # 1. hook length
    if hw > 15:
        add("FAIL", "hook-length", f"hook has {hw} words (> 15). Cut to 12 or fewer.")
    elif hw > 12:
        add("WARN", "hook-length", f"hook has {hw} words; 12 or fewer is safer.")
    else:
        add("OK", "hook-length", f"hook {hw} words, ~{hw * sec_per_word:.1f} s")
    first_sentence = re.split(r"[.!؟?…]", hook)[0]
    fw = len(words(first_sentence))
    if fw * sec_per_word > 3.2:
        add("FAIL", "hook-time",
            f"first sentence «{first_sentence.strip()}» takes ~{fw * sec_per_word:.1f} s (> 3 s).")
    else:
        add("OK", "hook-time", f"first sentence ~{fw * sec_per_word:.1f} s")

    # 2. topic in the first 5 words: at least one Persian content word, not filler
    # 3. jargon / Latin in hook
    latin = [w for w in LATIN_WORD_RE.findall(hook) if w.lower() not in allow]
    multi_allowed = [n for n in allow if " " in n and n in hook.lower()]
    latin = [w for w in latin if not any(w.lower() in n for n in multi_allowed)]
    if latin:
        add("FAIL", "hook-english", f"English words in the hook: {', '.join(latin)}")
    j_hook = has_any(hook, jargon)
    if j_hook:
        add("FAIL", "hook-jargon", f"jargon in the hook: {', '.join(j_hook)}")
    cutoff = int(len(lines) * 0.8)
    for i, l in enumerate(lines[1:cutoff], start=2):
        j = has_any(l, jargon)
        if j and "اسم فنی" not in l:
            add("WARN", "jargon-early",
                f"line {i}: {', '.join(j)} before the last 20% (explain first, name it at the end)")

    # 4. openers and hype
    op = [o for o in OPENERS if hook.startswith(o) or o in hook]
    if op:
        add("FAIL", "opener", f"hook opens with a greeting or preamble: {', '.join(op)}")
    for i, l in enumerate(lines, start=1):
        h = has_any(l, HYPE)
        if h:
            add("FAIL", "hype", f"line {i}: banned word {', '.join(h)}")

    # 5. line length
    for i, (l, c) in enumerate(zip(lines, counts), start=1):
        if c * sec_per_word > 4.2:
            add("WARN", "long-line", f"line {i}: {c} words, ~{c * sec_per_word:.1f} s (> 4 s). Split it.")

    # 6. total
    if a.target:
        lo, hi = a.target * 0.85, a.target * 1.15
        lvl = "OK" if lo <= total_s <= hi else "WARN"
        add(lvl, "length", f"{total_w} words, ~{total_s:.0f} s at {a.pace:.0f} wpm (target {a.target:.0f} s)")
    else:
        add("OK", "length", f"{total_w} words, ~{total_s:.0f} s at {a.pace:.0f} wpm")

    # 7. a number early (proof by ~8 s)
    t = 0.0
    early_num = False
    for l, c in zip(lines, counts):
        if NUMBER_RE.search(l):
            early_num = True
            break
        t += c * sec_per_word
        if t > 8:
            break
    if not early_num:
        add("WARN", "proof-early", "no number or proof in the first ~8 s")

    # 8. talking to "you"
    first3 = " ".join(lines[:3])
    if not (has_any(first3, YOU_MARKERS) or YOU_RE.search(first3)):
        add("WARN", "viewer", "the first 3 lines never talk to «تو»; the viewer may not see themselves")

    # 9. one ask
    kinds = {k for k, vs in ASKS.items() for l in lines if has_any(l, vs)}
    if len(kinds) > 1:
        add("FAIL", "one-ask", f"more than one ask: {', '.join(sorted(kinds))}. Keep one.")
    elif not kinds:
        add("WARN", "one-ask", "no ask found (send, comment keyword, follow, save)")
    else:
        add("OK", "one-ask", f"one ask: {kinds.pop()}")

    # 10. re-hook between 35% and 65%
    n = len(lines)
    mid = lines[int(n * 0.35):max(int(n * 0.65), int(n * 0.35) + 1)]
    if n >= 6 and not any(has_any(l, REHOOK) or NUMBER_RE.search(l) for l in mid):
        add("WARN", "re-hook", "no re-hook (twist, «ولی», a number) in the middle")

    # 11. typography
    for i, l in enumerate(lines, start=1):
        if re.search(r"(?:^|\s)ن?می\s(?=[؀-ۿ])", l):
            add("WARN", "zwnj", f"line {i}: «می » with a space; use ZWNJ (می‌)")
        if re.search(r"[يك]", l):
            add("FAIL", "arabic-letters", f"line {i}: Arabic ي or ك; use ی and ک")
        if "—" in l:
            add("WARN", "em-dash", f"line {i}: em dash; use a comma or a full stop")
        if re.search(r"\.\.\.", l):
            add("WARN", "ellipsis", f"line {i}: «...»; use «…»")
    fc = sum(1 for l in lines for p in FALSE_CONTRAST if re.search(p, l))
    if fc > 1:
        add("WARN", "false-contrast", f"{fc} «نه X، بلکه Y» shapes; keep at most one")

    fails = [r for r in results if r["level"] == "FAIL"]
    if a.json:
        print(json.dumps({"words": total_w, "seconds": round(total_s, 1),
                          "results": results, "pass": not fails},
                         ensure_ascii=False, indent=2))
    else:
        print(f"hook: {hook}")
        for r in results:
            print(f"  {r['level']:<4}  {r['check']:<15} {r['msg']}")
        print("PASS" if not fails else f"FAIL ({len(fails)})")
    return 1 if fails else 0


if __name__ == "__main__":
    sys.exit(main())
