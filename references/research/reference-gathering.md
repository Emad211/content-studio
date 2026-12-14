# Gathering visual references by topic (Pinterest + alternatives)

Tested 2026-10-27 on this machine (Windows 11, Iran network, no VPN needed for the paths marked WORKS).
All "tested" lines were actually run; "untested" is marked. Scratch dir: `references/research/pinterest-test/` (samples kept in `samples/`).

## 0. Network facts (important)

- Local proxy port 10808 is LISTENING but `curl -x socks5h://127.0.0.1:10808` and `-x http://...` both returned `000` for every site -> treat the VPN proxy as DOWN/unusable for curl. Everything below worked **direct**.
- Pinterest (`www.pinterest.com`, `i.pinimg.com`, `v1.pinimg.com`) is reachable **directly**. A bare `curl` with no UA gets 429; a Chrome UA gets 200.
- `https://i.pinimg.com/736x/` (directory) = 403 and `widgets.pinterest.com/` = 404: these are just bad probe URLs, not blocking. Real image paths download fine (200).
- Several sites (Dribbble 202 JS-challenge, Behance/Vimeo/CodePen/Giphy 403) block plain curl/python. **`https://r.jina.ai/<url>` bypasses all of these** (Jina fetches server-side): returned 200 with markdown for Dribbble, Behance, Vimeo, CodePen, Are.na.
- The CDNs (cdn.dribbble.com, i.vimeocdn.com, cloudfront for Are.na) are reachable directly for file downloads even when the HTML site is not.

## 1. Pinterest — what works / doesn't

| Method | Result |
|---|---|
| **`pinterest-dl search "<topic>"` (pip, 1.3.0, default `--client api`)** | **WORKS, no login.** 8 images in ~15 s; 12 pins incl. video in ~76 s (`--delay 0.2` but API paging is slow). Returns `i.pinimg.com/originals/...` jpg/png/**gif** plus HLS video where the pin is a video. |
| `pinterest-dl search ... --video` | **WORKS.** Downloads HLS (`v1.pinimg.com/videos/iht/hls/...m3u8`) and remuxes to `.mp4` with ffmpeg (needs ffmpeg on PATH). 9 of 12 "code animation motion graphics" results were mp4 (1-8 MB, 736x414 or 1080x1920, 15 s). |
| `pinterest-dl search ... --caption json` | Writes sidecar `.json` per item: `alt` (auto-generated description!), `origin` pin URL, `resolution`, `media_stream.video.url/duration/resolution`. |
| `pinterest-dl search ... --json` | Prints structured JSON to stdout (items with src/alt/origin/resolution/media_stream; no files were written in my run) - good for choosing before downloading. |
| `gallery-dl <pin or board URL>` (1.32.18) | WORKS for image pins (`/pin/<id>/`) and boards. **Search URLs unsupported** ("Unsupported URL"). Video pins fail unless yt-dlp is importable in its own env. |
| `yt-dlp "https://www.pinterest.com/pin/<numeric id>/"` | **WORKS** for numeric pin ids (video pin -> 297 KB mp4). Fails (404) for the ephemeral `e1_...` ids that pinterest-dl prints in `origin` — for those use the `media_stream.video.url` m3u8 instead. |
| `ffmpeg -i <m3u8> -c copy out.mp4` | WORKS directly on the HLS URL (harmless "Invalid NAL unit" warnings with `-t` cut). |
| curl on `/search/pins/?q=` | 200 but 1 MB client-rendered shell: no pin data in HTML (no `pin_id`, no results). Not usable by itself. |
| curl on `/pin/<id>/` | 200, ~1 MB shell, no og:image/video in static HTML. Not usable; use yt-dlp/gallery-dl. |
| `/resource/BaseSearchResource/get/` | 403 "Invalid Resource Request" (needs XHR headers/cookies/csrf). Skip; pinterest-dl already wraps this. |
| `widgets.pinterest.com/v3/pidgets/boards/<user>/<board>/pins/` | Reachable (JSON error "Board not found" for my guessed board = endpoint alive). Needs a real `user/board`; returns pins of a *known public board* only — no search. Untested with a real board. |
| `api.pinterest.com/v5/...` | 401 "Authentication failed". Official API needs a developer app + OAuth token; search is not offered to standard apps. Not worth it. |
| `py3-pinterest` | Not installed/tested; needs email+password login (violates read-only/no-login policy). Skip. |
| **DuckDuckGo discovery** (`site:pinterest.com <topic> motion graphics`) | **Viable.** Returns `/ideas/<topic>/<id>/` hubs and numeric `/pin/<id>/` pages (10 results; alt-text snippets are useful descriptions, regional subdomains like `in.pinterest.com`, `de.pinterest.com` appear). Feed numeric pin URLs to `yt-dlp`/`gallery-dl`. Weak for bulk — pinterest-dl is far better. |

Quality note: Pinterest search for "programming motion graphics" returns lots of stock/slop (wallpapers, posters). Plan on pulling 40-100 and filtering with a vision pass (contact sheet) and `--resolution 512x512`.

## 2. Alternatives — tested from this machine

| Source | No-login search? | Direct from here | Via r.jina.ai | Media download | Verdict |
|---|---|---|---|---|---|
| **Are.na** | **Yes, open JSON API** `https://api.are.na/v2/search/channels?q=...`, `/v2/channels/<slug>/contents?per=N`, no key | `curl`/`requests` **works with a non-browser UA** (`claude-motion-studio/0.1`, `curl/..`, `python-requests`). A "Mozilla/..." browser UA gets **403 "Automated access blocked"** (inverse of normal!). `/v2/search/blocks` returned 403. | works | Image URLs on `d2w9rnfcy7mm78.cloudfront.net` (GIFs 1-3 MB, 200). Sometimes first hit returns 202/0 bytes (CloudFront still generating): retry. | **Best open-API source.** Curated channels like "Motion Graphics" (959 blocks) = human-curated pro refs incl. GIFs. |
| **Dribbble** | Search page `dribbble.com/search/<q>` | 202 (JS challenge) | **200**: lists `/shots/<id>-slug` + thumbs | `cdn.dribbble.com/userupload/.../large-*.mp4` and `still-*.png` direct **200** (880 KB mp4). Get them from the shot page via jina. | **Excellent for animated UI/motion shots**; two-step (search via jina -> shot via jina -> CDN download). |
| **Behance** | `behance.net/search/projects/<q>` | 403 | **200** (project list + gallery URLs) | image host `mir-cdn.behance.net` (404 on root; per-image untested) | Usable for discovery (gallery URLs); media extraction untested. |
| **Vimeo** | search / categories / staff picks | 403 | **200** (titles, `vimeo.com/<id>`, `i.vimeocdn.com` thumbs) | Thumbs download (200). **yt-dlp video download FAILS**: 403 even with `--impersonate chrome` (curl_cffi 0.11-0.14 required; 0.17 breaks yt-dlp) -> IP blocked. | Browse + thumbnails only; no video. |
| **YouTube** | `yt-dlp "ytsearch5:<q>"` | **works** (flat-playlist print of title/duration/url) | – | `yt-dlp` downloads (not tested for size) | Good for "making of"/showreels; heavy. |
| **LottieFiles** | `lottiefiles.com/search?q=...`, `/free-animations/<topic>` | 200 (page), 404 on guessed `/api/v1/...` | 200 (lists `/free-animation/<slug>-<id>` pages) | JSON URL on `assets-v2.lottiefiles.com` (root 403). Exact JSON link **not extracted** (untested). | Great because Lottie JSON = code (keyframes). Needs Playwright to grab the `.json`/`.lottie` download URL, or find via page network log. Marked UNTESTED for download. |
| **CodePen** | `codepen.io/search/pens?q=` | 403 | 200 (JS-rendered; results mostly missing in text) | `https://codepen.io/<user>/pen/<id>` + `.js/.css` suffixes give source | Needs browser; low priority. |
| Awwwards, Muzli, Mobbin | pages | 200 direct | - | not tested for media | Browse only; Mobbin is login-walled for most content. |
| Savee, Cosmos | 301/307 redirects to login/app | – | – | – | Login-gated; skip. |
| Giphy API (public key) | – | 403 | – | – | Skip. Tenor page 200 direct (untested scrape). |
| Motionographer | – | `000` timeout | – | – | Unreachable from here without VPN. |

## 3. Recommended pipeline (ranked)

1. **Pinterest via `pinterest-dl search`** (primary): `"<topic> motion graphics"`, plus variants (`kinetic typography`, `code animation`, `UI animation`, `tech explainer`), 40-80 each, `--video --caption json`.
2. **Dribbble via jina** (animated shots, mp4) — highest pro-quality, motion-specific.
3. **Are.na API** — curated moodboard channels; also lets you search other people's reference channels.
4. **YouTube `ytsearch`** — showreels/explainers for cut rhythm analysis (use `--download-sections` to take 20 s).
5. **LottieFiles** — when you need to reuse actual animation structure (needs Playwright for the JSON link).
6. Behance/Vimeo — discovery/thumbnails only (jina).
7. DDG `site:pinterest.com` — fallback when pinterest-dl breaks (Pinterest changes its API often); feed `/pin/<numeric>/` to yt-dlp.

Then: for each file run `analyze_ref.py` -> view the contact sheet (Claude Read tool on the .jpg) -> read the style card numbers -> write moodboard.

## 4. Commands that were tested

```powershell
# one-time setup (venv avoids polluting global python)
py -3.12 -m venv venv
.\venv\Scripts\python.exe -m pip install pinterest-dl gallery-dl scenedetect opencv-python pillow numpy requests
# yt-dlp is global (py 3.13). For Vimeo impersonation it needs: py -3.13 -m pip install "curl_cffi>=0.11,<0.15"  (still blocked by IP though)
```

```powershell
# Pinterest search -> images/gif/mp4 + json sidecars (TESTED, no login)
.\venv\Scripts\pinterest-dl.exe search "code animation motion graphics" -o refs/pin_code -n 40 --video --caption json --timeout 25 --delay 0.5
# Images only, skip tiny ones
.\venv\Scripts\pinterest-dl.exe search "programming motion graphics" -o refs/pin_prog -n 40 -r 512x512
# preview results as JSON without downloading
.\venv\Scripts\pinterest-dl.exe search "kinetic typography" -n 10 --json
# multiple queries from a file
.\venv\Scripts\pinterest-dl.exe search -f queries.txt -o refs/pin -n 30 --video
# single pin / board (tested)
.\venv\Scripts\gallery-dl.exe -d refs/gdl "https://www.pinterest.com/pin/628111479364453341/"
yt-dlp -o "refs/%(id)s.%(ext)s" "https://www.pinterest.com/pin/628392954307817753/"
# HLS url from the sidecar json
ffmpeg -y -i "https://v1.pinimg.com/videos/iht/hls/c4/b5/3d/c4b53dbe5d237e345c29501fd14df51c.m3u8" -c copy out.mp4
```

```bash
# Dribbble search page -> shot URLs; shot -> mp4 (TESTED via jina)
curl.exe -s "https://r.jina.ai/https://dribbble.com/search/programming-animation" | grep -oE "https://dribbble\.com/shots/[0-9]+[^) \"]*" | sort -u
curl.exe -s "https://r.jina.ai/https://dribbble.com/shots/16579190-Macode-Landing-Page-Animation" | grep -oE "https://cdn\.dribbble\.com/userupload/[^) \"]+\.(mp4|png)" | sort -u
curl.exe -o shot.mp4 "https://cdn.dribbble.com/userupload/40461596/file/large-f8bdfda639addfd4398a76bdd374b006.mp4"   # 200 direct
# Vimeo/Behance discovery (thumbs only)
curl.exe -s "https://r.jina.ai/https://vimeo.com/search?q=motion+graphics+coding" | grep -oE "https://vimeo\.com/[0-9]+" | sort -u
# YouTube search (tested)
yt-dlp --flat-playlist --print "%(title)s | %(duration)s | %(url)s" "ytsearch10:motion graphics programming explainer"
yt-dlp -f "bv*[height<=720]" --download-sections "*0-20" -o "refs/yt_%(id)s.%(ext)s" <url>   # first 20 s (untested)
```

```python
# Are.na (TESTED): NON-browser User-Agent required, no key
import requests, pathlib, time
H = {"User-Agent": "claude-motion-studio/0.1"}
q = "motion graphics"
chs = requests.get("https://api.are.na/v2/search/channels", params={"q": q, "per": 10}, headers=H, timeout=20).json()["channels"]
for c in chs: print(c["slug"], c["length"], c["title"])
slug = chs[0]["slug"]
blocks = requests.get(f"https://api.are.na/v2/channels/{slug}/contents", params={"per": 40}, headers=H, timeout=20).json()["contents"]
out = pathlib.Path("refs/arena"); out.mkdir(parents=True, exist_ok=True)
for b in blocks:
    img = b.get("image")
    if not img: continue
    url = img["original"]["url"]
    for _ in range(3):                      # CloudFront sometimes answers 202/empty first
        r = requests.get(url, timeout=40)
        if r.status_code == 200 and r.content: break
        time.sleep(2)
    else: continue
    (out / f'{b["id"]}.{img["content_type"].split("/")[-1]}').write_bytes(r.content)
```

### Learning from a reference (TESTED): `references/research/analyze_ref.py`
```powershell
.\venv\Scripts\python.exe -I references\research\analyze_ref.py refs\pin_code\xyz.mp4 refs\analysis 12
```
Outputs `<stem>_sheet.jpg` (4-column contact sheet with timestamps: open it with the Read tool) and `<stem>_card.json`:
`w/h/fps/duration`, `motion{mean_diff, peak_diff, active_ratio, bursts_sec[], burst_median_len_sec}` (frame-diff, bursts merged if gaps < 0.3 s), `cuts_sec` + `avg_shot_len_sec` (PySceneDetect ContentDetector thr 22), `palette[6]` (k-means hex + share), `luma_mean/std`, `dark_theme`.
Result on a real pin (15 s code-typography loop, 736x414@30): 1 shot (no cuts), motion bursts 0-6.8 s / 7.6-10 s / 11.8-14.3 s, i.e. ~2.4 s median animation phrase, palette teal-grey (#71949d, #5c747a, #1a2424 near-black, #cfe7eb highlight), mean_diff 2.7 -> calm-medium energy. GIF sample: 800x600, 7.9 s, 90 % flat #b0c0cb background, tiny bursts (0.18 s) -> subtle micro-interactions.
Quick alternatives with plain ffmpeg (tested): `ffmpeg -i in.mp4 -vf "fps=2,scale=320:-1,tile=5x3" -frames:v 1 sheet.jpg`; PySceneDetect CLI: `scenedetect -i in.mp4 detect-content list-scenes`.
Caveats: GIF frame timing in OpenCV is approximated by the ffprobe fps; per-frame diff over-counts typed-text (stepped) animation; ease curves/durations of individual elements need a manual look at 24-fps frame strips (`ffmpeg -vf fps=24`).

## 5. Style card template (what to write per reference)
`source/pin url | duration | fps | aspect | shots & cuts (list, avg shot len) | motion bursts (start-end s, typical 0.2-0.6 s eases, hold times) | palette (hex+role: bg/primary/accent/text) | type (mono/sans, size relative to frame) | camera/3D? | loop? | easing guess | one-line "steal this" lesson`. Fill numbers from the card JSON; describe visuals from the contact sheet.

## 6. Legal / ToS notes
- Pinterest ToS forbid automated scraping/bots without permission; `pinterest-dl`/`gallery-dl` use unofficial endpoints. Keep it **personal, low-volume, read-only** (no login, no cookies, `--delay >= 0.5`, tens of items per job, cache results), never post/like/save.
- Downloaded material is other people's copyrighted work: use only as **private study references** (palette, timing, composition). Do not redistribute, re-upload, embed in deliverables, or train on it; do not trace/copy designs. Keep `refs/` out of version control and out of published bundles; record source URL + author for attribution in the moodboard.
- Are.na API is open and permitted (identify yourself in the User-Agent; their rule blocks anonymous browser-spoofing). Dribbble/Behance/Vimeo via jina: respects robots at Jina's level but still ToS-grey: personal reference only. Vimeo videos are blocked anyway.
- Pinterest official API v5 is the compliant route (developer app + OAuth + approval; search not generally available) — not practical here.
- Delete large downloads after analysis; keep only style cards and a few thumbnails.

## 7. Packages to install
- `py -3.12 -m pip install pinterest-dl gallery-dl scenedetect opencv-python pillow numpy requests` (pinterest-dl 1.3.0, gallery-dl 1.32.18, scenedetect 0.7.2, opencv-python 5.0.0.93, pillow 13, numpy 2.5; scenedetect has no `[opencv]` extra in 0.7 - install opencv-python separately)
- System: `ffmpeg`, `ffprobe` (present), `yt-dlp` (present, 2026.08.19), `curl.exe`
- Optional: `curl_cffi>=0.11,<0.15` for yt-dlp `--impersonate` (does not unblock Vimeo here), `playwright` (for Lottie JSON links / CodePen), `scikit-learn` (not needed: palette uses cv2.kmeans)
- Not recommended: `py3-pinterest` (login required).

## 8. Open items / not verified
- LottieFiles `.json` download URL extraction, Behance image download, CodePen pen source via jina, `pinterest-dl --client chromium` fallback, widgets API with a real board, `yt-dlp --download-sections` on YouTube.
- Rate limits for bulk (>100 pins) Pinterest searches were not stress-tested.
