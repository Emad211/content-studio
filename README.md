<p align="center"><img src=".github/assets/banner.png" alt="Content Studio — taste is numbers, not adjectives" width="100%"></p>

<p align="center">
  <a href="#-نصب-در-سه-قدم"><b>نصب</b></a> ·
  <a href="#-چی-داخلشه"><b>محتوا</b></a> ·
  <a href="#-اولین-درخواست"><b>شروع</b></a> ·
  <a href="#english"><b>English</b></a> ·
  <a href="https://instagram.com/emad_builds_systems"><b>Instagram</b></a> ·
  <a href="https://t.me/Emad_Warehouse"><b>Telegram</b></a>
</p>

<div dir="rtl">

## استودیو چیه؟

یه پوشه‌ست که وقتی ایجنتت رو توش باز کنی، تبدیل می‌شه به یه موشن‌دیزاینر و تدوینگر که قانون داره.

**فقط مال کلاد کد نیست.** با **Claude Code**، **Codex**، **Gemini CLI**، **Cursor** و هر ایجنتی که `AGENTS.md` رو بخونه کار می‌کنه. مهارت‌ها فایل Markdown ساده‌ان و ابزارها اسکریپت معمولی.

ریل‌هایی که توی پیج [@emad_builds_systems](https://instagram.com/emad_builds_systems) می‌بینی (از جمله اون که ۱۸۰ هزار ویو خورد) با همین ساخته شدن.

### چرا ویدیوهای هوش مصنوعی بی‌روح می‌شن؟

چون بهش می‌گیم «قشنگش کن». «قشنگ» دستور نیست؛ صفته. هوش مصنوعی جای خالیِ صفت رو با میانگین همه‌ی ویدیوهای دنیا پر می‌کنه: گلوی نئونی، ذره‌های شناور، گرادیان بنفش، فنرهای بی‌دلیل.

قانون اصلی این استودیو یه جمله‌ست: **سلیقه باید عدد باشه.**

| به‌جای اینکه بگی | استودیو اینو می‌نویسه |
|---|---|
| «رنگ گرم» | `#FF5A14` فقط روی یک عنصر در هر قاب |
| «نرم بیاد» | `cubic-bezier(0.16, 1, 0.3, 1)` در ۱۸ فریم |
| «روون باشه» | ۳۰ فریم، ساعت مجازی، هر فریم تابع دقیق زمان |
| «مدرن باشه» | لیست ممنوعه: گلو، گرادیان بنفش، بارون ایموجی، … |
| «حرفه‌ای باشه» | ‎-14 LUFS، منطقه‌ی امن اینستاگرام، چک‌لیست QA |

<p align="center"><img src=".github/assets/ship-it.gif" alt="ship-it: a sample made with the studio" width="720"></p>
<p align="center"><sub>نمونه‌ی <code>samples/ship-it</code>: ۱۸ ثانیه، کد کاملش توی <code>samples/ship-it/src</code> هست.</sub></p>

## 📦 چی داخلشه

| | تعداد | کجا |
|---|---|---|
| مهارت (Skill) | **۵۲** | `.claude/skills/`: موشن، تدوین، زیرنویس فارسی، هوک، کپشن، صدا |
| سبک بصری | **۴۳** | `styles/`: هر کدوم با پالت hex، فونت، منحنی حرکت و لیست ممنوعه |
| ابزار آماده | **۲۵** | `tools/`: تدوین با EDL، رونویسی محلی، حذف پس‌زمینه، خروجی و چک اینستاگرام |
| فایل قانون | **۱۰** | `rules/`: اعداد اینستاگرام، لیست ممنوعه، QA، بودجه‌ی فریم، صدا |
| نمونه‌کار | **۳** | `samples/`: با `recipe.md` که دقیقاً می‌گه چطور ساخته شد |

دو نقطه‌ی ورود دارد:

- **موشن‌گرافیک:** `motion-graphics`، با موتور [HyperFrames](https://github.com/heygen-com/hyperframes) (HTML که به ویدیو تبدیل می‌شه)
- **تدوین:** `video-editing` و `creator-edit`، برای فیلم‌هایی که خودت گرفتی

## ✅ پیش‌نیازها

| | |
|---|---|
| **یه ایجنت کدنویس** | Claude Code (پیشنهاد اصلی)، Codex، Gemini CLI یا Cursor، با حساب فعالِ همون ابزار. **استودیو رایگانه؛ ایجنت‌ها معمولاً اشتراک خودشون رو می‌خوان.** |
| Node.js | نسخه‌ی ۲۲ یا بالاتر |
| Python | نسخه‌ی ۳.۱۲ |
| ffmpeg | روی PATH |
| git | |
| کارت گرافیک | اختیاری. فقط برای حذف پس‌زمینه با GPU، تفکیک صدا و ارتقای کیفیت (NVIDIA) |

## 🚀 نصب با یه دستور

ویندوز (PowerShell):

```powershell
irm https://raw.githubusercontent.com/Emad211/content-studio/main/get.ps1 | iex
```

مک و لینوکس:

```bash
curl -fsSL https://raw.githubusercontent.com/Emad211/content-studio/main/get.sh | bash
```

این دستور ریپو رو توی پوشه‌ی `content-studio` دانلود می‌کنه و ابزارها رو نصب می‌کنه (حدود ۳ گیگ، همه داخل پوشه‌ی `.toolbox/` خود ریپو). اول چک می‌کنه چیزی کم نباشه و اگه کم بود، دستور نصبش رو بهت می‌ده. ابزارهای GPU جدا نصب می‌شن: `-Part gpu`.

<details>
<summary>نصب دستی (اگه خودت می‌خوای قدم‌به‌قدم بری)</summary>

```bash
git clone https://github.com/Emad211/content-studio.git
cd content-studio
pwsh -File tools/setup/install.ps1   # ویندوز
bash tools/setup/install.sh          # مک و لینوکس
```

</details>

**بعدش: ایجنتت رو توی همین پوشه باز کن**

```bash
cd content-studio
claude      # یا: codex  /  gemini  /  باز کردن پوشه در Cursor
```

همین. ایجنت `AGENTS.md` رو می‌خونه (کلاد از طریق `CLAUDE.md` و جمینای از طریق `GEMINI.md`) و از اینجا به بعد قوانین استودیو رو رعایت می‌کنه.

## 💬 اولین درخواست

```text
یه تیزر ۱۵ ثانیه‌ای ۹:۱۶ با سبک swiss-grid بساز که بگه «بک‌آپ نداشتی؟»
```

```text
ویدیوی inbox/talk.mp4 رو برای ریلز تدوین کن: سکوت‌ها رو بِبُر، زیرنویس فارسی کلمه‌به‌کلمه بذار.
```

```text
برای این ریل سه تا هوک بنویس و برای هر کدوم بگو چرا غریبه‌ی اکسپلور وایمیسه.
```

## 🧭 روش کار استودیو

ایجنت توی این پوشه همیشه این مسیر رو می‌ره و هیچ مرحله‌ای رو جا نمی‌ندازه:

1. **رفرنس واقعی:** ۸ تا ۱۵ نمونه‌ی واقعی پیدا و اندازه‌گیری می‌کنه، نه از خیالش.
2. **همه‌ی سؤال‌ها در یک پیام:** طول، متن، لوپ، رنگ برند، فوتیج.
3. **استوری‌بورد:** جدول شروع، پایان، تصویر و ترنزیشن، قبل از هر خط کد.
4. **سه فریم ثابت** برای تأیید تو.
5. **کانتکت‌شیت:** یک فریم در هر ثانیه، و چک با `rules/qa-checklist.md`.
6. **رندر نهایی:** با چک ریتم و، اگه لوپه، چک پیکسلیِ لوپ.
7. **یادگیری:** هر بازخوردت تبدیل می‌شه به یه قانون توی `learning/`.

## 🎨 برند خودت

- `brand/_TEMPLATE.md` رو کپی کن توی `brand/<اسم-برندت>/BRAND.md` و پالت و فونتت رو عدد بنویس.
- `brand/voice.md` رو یک بار پر کن. همه‌ی مهارت‌های نویسندگی (هوک، کپشن، سناریو) قبل از نوشتن اینو می‌خونن.

## 🗂 نقشه‌ی پوشه‌ها

```text
.claude/skills/   ۵۲ مهارت
styles/           ۴۳ سبک (هر کدوم یه STYLE.md نُه‌بخشی)
rules/            قانون‌ها: اینستاگرام، ممنوعه‌ها، QA، صدا، فریم
tools/            اسکریپت‌ها + tools/setup (نصب)
brand/            قالب برند، voice.md، فونت‌های فارسی (OFL)
samples/          نمونه‌کارها با دستور ساخت
references/       تحقیق‌ها و درس‌های رفرنس
projects/         کارهای تو (گیت‌ایگنور: از سیستمت بیرون نمی‌ره)
inbox/            فوتیج خام (گیت‌ایگنور)
```

## 🙏 قدردانی

این استودیو روی کار آدم‌های خوبی ساخته شده: HyperFrames، Nate Herk، Melvyn Malherbe، PHANTOMTONYT، Jake Schincariol، ElevenLabs، Diffusion Studio و claude-video-2. لیست کامل و مجوز هر کدوم توی [THIRD_PARTY_NOTICES.md](THIRD_PARTY_NOTICES.md) هست.

### ⭐ اگه به دردت خورد

یه **ستاره** بالای همین صفحه بهش بده؛ تنها حقوقیه که این تدوینگر می‌گیره.
ریلی که باهاش ساختی رو تگ کن: [@emad_builds_systems](https://instagram.com/emad_builds_systems) · آپدیت‌ها توی کانال تلگرام: [t.me/Emad_Warehouse](https://t.me/Emad_Warehouse)

</div>

---

<a id="english"></a>

## English

**Content Studio** is a folder that turns your coding agent (**Claude Code, Codex, Gemini CLI, Cursor**, or any agent that reads `AGENTS.md`) into a motion designer and video editor with rules. Open your agent inside it and it follows one principle: **taste is numbers, not adjectives.** It writes hex codes, easing curves, frame counts, loudness targets and an explicit ban list (no aimless neon glow, no purple gradients, no bouncy springs on everything). It never relies on words like "clean" or "modern".

**Inside:** 52 skills, 43 visual styles, 25 ready tools, 10 rule files and 3 samples with full recipes. Motion is rendered with [HyperFrames](https://github.com/heygen-com/hyperframes) (HTML → video, deterministic per frame). Editing covers EDL cuts, local transcription, Persian word-timed captions, background matting, and Instagram export and safe-zone checks.

**Requirements:** a coding agent with an active plan (the studio is free; the agents usually are not), Node 22+, Python 3.12, ffmpeg, git. An NVIDIA GPU is optional.

```bash
irm https://raw.githubusercontent.com/Emad211/content-studio/main/get.ps1 | iex              # Windows (PowerShell)
curl -fsSL https://raw.githubusercontent.com/Emad211/content-studio/main/get.sh | bash   # macOS / Linux
cd content-studio
claude                                  # or: codex / gemini / open the folder in Cursor
```

If it helps you, a ⭐ is the only salary this editor gets.

Everything installs into `.toolbox/` inside the repo (or `$STUDIO_TOOLBOX`). Your projects and footage live in `projects/` and `inbox/`, which are gitignored.

**License:** MIT for the studio's own files. Bundled third-party skills, styles and fonts keep their licenses (MIT, Apache-2.0, OFL): see [THIRD_PARTY_NOTICES.md](THIRD_PARTY_NOTICES.md).
