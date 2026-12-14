#!/usr/bin/env python3
"""Tests for tools/caption_fa.py against brand/caption-playbook.md."""

import json
import os
import re
import subprocess
import sys
import unittest

TOOLS_DIR = os.path.dirname(os.path.abspath(__file__))
REPO_ROOT = os.path.dirname(TOOLS_DIR)
PLAYBOOK_PATH = os.path.join(REPO_ROOT, "brand", "caption-playbook.md")
CAPTION_FA_PATH = os.path.join(TOOLS_DIR, "caption_fa.py")

sys.path.insert(0, TOOLS_DIR)
import caption_fa  # noqa: E402


def load_post5_caption():
    with open(PLAYBOOK_PATH, encoding="utf-8") as fh:
        md = fh.read()
    m = re.search(r"## 8\. Worked example:[^\n]*\n+```[^\n]*\n(.*?)\n```", md, re.DOTALL)
    if not m:
        raise AssertionError("Could not find §8 worked example code block in brand/caption-playbook.md")
    return m.group(1)


GOOD_CAPTION = load_post5_caption()


def get_check(result, name):
    for c in result["checks"]:
        if c["check"] == name:
            return c
    raise AssertionError(f"Check {name!r} missing from result: {[c['check'] for c in result['checks']]}")


class CaptionFaTests(unittest.TestCase):
    def assertCheckFail(self, result, check_name):
        chk = get_check(result, check_name)
        self.assertEqual(chk["status"], "FAIL", f"Expected {check_name} FAIL, got {chk}")
        self.assertGreaterEqual(result["fails"], 1)
        self.assertTrue(chk["lines"], f"Expected line numbers on FAIL for {check_name}")
        self.assertTrue(chk["hint"], f"Expected fix hint on FAIL for {check_name}")

    def test_playbook_post5_passes(self):
        res = caption_fa.analyse(
            GOOD_CAPTION,
            hook="رییس اداره‌ی من گرون‌ترین کارمنده",
            series="اداره",
            keywords=["تیم چندایجنتی", "Claude Code"],
        )
        self.assertEqual(res["verdict"], "PASS", res["checks"])
        self.assertEqual(res["fails"], 0)
        self.assertEqual(res["warns"], 0)
        self.assertEqual(len(res["visible"]), 40)
        self.assertTrue(res["truncated"])

    def test_fail_hook_repeat(self):
        res = caption_fa.analyse(GOOD_CAPTION, hook="این اداره رو واقعاً دارم. فقط آدم توش نیست.")
        self.assertCheckFail(res, "HOOK_REPEAT")

        res_near = caption_fa.analyse(GOOD_CAPTION, hook="این اداره رو واقعا دارم فقط آدم توش نیست")
        self.assertCheckFail(res_near, "HOOK_REPEAT")

    def test_fail_greeting_first(self):
        bad = "سلام دوستان، این اداره رو واقعاً دارم.\n\n" + "\n".join(GOOD_CAPTION.splitlines()[2:])
        self.assertCheckFail(caption_fa.analyse(bad), "OPENING")

    def test_fail_hashtag_first(self):
        bad = "#هوش_مصنوعی این اداره رو واقعاً دارم.\n\n" + "\n".join(GOOD_CAPTION.splitlines()[2:])
        self.assertCheckFail(caption_fa.analyse(bad), "OPENING")

    def test_fail_emoji_first(self):
        bad = "🔥 این اداره رو واقعاً دارم.\n\n" + "\n".join(GOOD_CAPTION.splitlines()[2:])
        self.assertCheckFail(caption_fa.analyse(bad), "OPENING")

    def test_fail_zero_asks(self):
        bad = GOOD_CAPTION.replace(
            "زیر همین پست بنویس «اداره» 👇 فایل راه‌اندازی رو برات می‌فرستم.",
            "فایل راه‌اندازی آماده است.",
        )
        self.assertCheckFail(caption_fa.analyse(bad), "ONE_ASK")

    def test_fail_two_asks(self):
        bad = GOOD_CAPTION.replace(
            "زیر همین پست بنویس «اداره» 👇 فایل راه‌اندازی رو برات می‌فرستم.",
            "زیر همین پست بنویس «اداره» 👇 این پست رو سیو کن تا گمش نکنی.",
        )
        self.assertCheckFail(caption_fa.analyse(bad), "ONE_ASK")

    def test_fail_series_missing(self):
        bad = "\n".join(l for l in GOOD_CAPTION.splitlines() if not l.startswith("پرونده‌ی"))
        self.assertCheckFail(caption_fa.analyse(bad, series="اداره"), "SERIES_SIGNATURE")

    def test_fail_too_many_emoji(self):
        bad = GOOD_CAPTION.replace("👇", "👇🔥🚀")
        self.assertCheckFail(caption_fa.analyse(bad), "EMOJI")

    def test_fail_hashtags_too_few(self):
        bad = GOOD_CAPTION.replace("#هوش_مصنوعی #claudecode #ایجنت", "#هوش_مصنوعی #ایجنت")
        self.assertCheckFail(caption_fa.analyse(bad), "HASHTAGS")

    def test_fail_hashtags_too_many(self):
        bad = GOOD_CAPTION.replace(
            "#هوش_مصنوعی #claudecode #ایجنت",
            "#هوش_مصنوعی #claudecode #ایجنت #برنامه_نویسی #اتوماسیون #هوش",
        )
        self.assertCheckFail(caption_fa.analyse(bad), "HASHTAGS")

    def test_fail_banned_hashtags(self):
        for tag in ("#explore", "#viral", "#fyp", "#foryou", "#explorepage"):
            with self.subTest(tag=tag):
                bad = GOOD_CAPTION.replace("#ایجنت", tag)
                self.assertCheckFail(caption_fa.analyse(bad), "BANNED_HASHTAGS")

    def test_fail_url(self):
        for url in ("https://example.com/setup", "t.me/example_channel"):
            with self.subTest(url=url):
                bad = GOOD_CAPTION.replace("فایل راه‌اندازی رو برات می‌فرستم.", f"لینک: {url}")
                self.assertCheckFail(caption_fa.analyse(bad), "NO_URL")

    def test_fail_banned_hype(self):
        for word in ("انقلابی", "باورنکردنی", "فوق‌العاده", "بی‌نظیر", "تا آخر ببین"):
            with self.subTest(word=word):
                bad = GOOD_CAPTION.replace("فقط آدم توش نیست.", f"یه سیستم {word} دارم.")
                self.assertCheckFail(caption_fa.analyse(bad), "BANNED_HYPE")

    def test_fail_zwnj_mi(self):
        bad = GOOD_CAPTION.replace("می‌کنه", "می کنه")
        self.assertCheckFail(caption_fa.analyse(bad), "ZWNJ")

    def test_fail_zwnj_ezafe(self):
        bad = GOOD_CAPTION.replace("اداره‌ی", "اداره ی")
        self.assertCheckFail(caption_fa.analyse(bad), "ZWNJ")

    def test_fail_zwnj_adjacent_space(self):
        bad1 = GOOD_CAPTION.replace("می‌کنه", "می\u200c کنه")
        self.assertCheckFail(caption_fa.analyse(bad1), "ZWNJ")
        bad2 = GOOD_CAPTION.replace("اداره‌ی", "اداره‌ی\u200c ")
        self.assertCheckFail(caption_fa.analyse(bad2), "ZWNJ")

    def test_fail_latin_digits_in_persian(self):
        bad = GOOD_CAPTION.replace("فقط آدم توش نیست.", "اینجا 40 نفر کار می‌کنن.")
        self.assertCheckFail(caption_fa.analyse(bad), "PERSIAN_DIGITS")

    def test_allow_latin_digits_in_code_and_latin_words(self):
        ok = GOOD_CAPTION.replace(
            "فقط آدم توش نیست.",
            "با GPT-4 و Python 3.12 و `port 8080` و خروجی 4K کار می‌کنه.",
        )
        res = caption_fa.analyse(ok)
        self.assertEqual(get_check(res, "PERSIAN_DIGITS")["status"], "PASS", res["checks"])

    def test_fail_ascii_ellipsis(self):
        bad = GOOD_CAPTION.replace("فقط آدم توش نیست.", "فقط آدم توش نیست...")
        self.assertCheckFail(caption_fa.analyse(bad), "ELLIPSIS")

    def test_fail_arabic_yeh_kaf(self):
        bad_yeh = GOOD_CAPTION.replace("این", "ا\u064aن")
        self.assertCheckFail(caption_fa.analyse(bad_yeh), "ARABIC_CHARS")
        bad_kaf = GOOD_CAPTION.replace("کار", "\u0643ار")
        self.assertCheckFail(caption_fa.analyse(bad_kaf), "ARABIC_CHARS")

    def test_fail_missing_keywords(self):
        res = caption_fa.analyse(GOOD_CAPTION, keywords=["تیم چندایجنتی", "عبارت_ناموجود"])
        self.assertCheckFail(res, "KEYWORDS")

    def test_fail_length_limit(self):
        filler = "\n" + ("تست " * 550)
        bad = GOOD_CAPTION + filler
        self.assertCheckFail(caption_fa.analyse(bad), "LENGTH")

    def test_cli_subprocess(self):
        env = os.environ.copy()
        env["PYTHONUTF8"] = "1"
        ok_proc = subprocess.run(
            [
                sys.executable,
                CAPTION_FA_PATH,
                "-",
                "--series",
                "--keywords",
                "تیم چندایجنتی,Claude Code",
            ],
            input=GOOD_CAPTION,
            text=True,
            encoding="utf-8",
            capture_output=True,
            env=env,
            check=False,
        )
        self.assertEqual(ok_proc.returncode, 0, ok_proc.stdout + ok_proc.stderr)
        self.assertIn("«… more»", ok_proc.stdout)
        self.assertIn("VERDICT  PASS", ok_proc.stdout)

        bad_caption = GOOD_CAPTION.replace("می‌کنه", "می کنه")
        bad_proc = subprocess.run(
            [sys.executable, CAPTION_FA_PATH, "-"],
            input=bad_caption,
            text=True,
            encoding="utf-8",
            capture_output=True,
            env=env,
            check=False,
        )
        self.assertEqual(bad_proc.returncode, 1)
        self.assertIn("line", bad_proc.stdout)
        self.assertIn("hint:", bad_proc.stdout)

        json_proc = subprocess.run(
            [sys.executable, CAPTION_FA_PATH, "-", "--json"],
            input=GOOD_CAPTION,
            text=True,
            encoding="utf-8",
            capture_output=True,
            env=env,
            check=False,
        )
        self.assertEqual(json_proc.returncode, 0)
        parsed = json.loads(json_proc.stdout)
        self.assertEqual(parsed["verdict"], "PASS")


if __name__ == "__main__":
    unittest.main()
