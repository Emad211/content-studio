"""Download Pinterest reference media found in a search page, then contact-sheet + analyse it.

Step 1 (in a browser — in-app browser pane or Playwright MCP): open
  https://www.pinterest.com/search/pins/?q=<topic words>     (no login needed; ignore the modal)
and run JS_COLLECT (printed by `--print-js`) in the page. Save its JSON output to refs.json.
Step 2:
  py -3.12 tools/pinterest_fetch.py refs.json --out references/moodboards/<topic> [--max 12]

Videos come from HLS (v1.pinimg.com/videos/iht/hls/...m3u8) via ffmpeg; images from i.pinimg.com
at 736x. Personal reference use only — never publish or redistribute downloaded pins.
"""
import argparse
import json
import os
import subprocess
import sys
import urllib.request

HERE = os.path.dirname(os.path.abspath(__file__))

JS_COLLECT = r"""
for (let i = 0; i < 4; i++) { window.scrollBy(0, 2500); await new Promise(r => setTimeout(r, 2000)); }
const hls = [...new Set(performance.getEntriesByType('resource').map(e => e.name.split('?')[0])
  .filter(u => /v1\.pinimg\.com\/videos\/iht\/hls\/.+\.m3u8$/.test(u) && !/_(\d+w|audio)\.m3u8$/.test(u)))];
const imgs = [...new Set([...document.querySelectorAll('img')]
  .map(i => i.currentSrc || i.src).filter(s => /i\.pinimg\.com\/(236x|474x|736x)\//.test(s))
  .map(s => s.replace(/\/(236x|474x)\//, '/736x/')))];
JSON.stringify({query: new URLSearchParams(location.search).get('q'), videos: hls, images: imgs})
"""


def fetch_video(url, dest):
    r = subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", url, "-c", "copy", dest], capture_output=True, text=True)
    return r.returncode == 0 and os.path.exists(dest) and os.path.getsize(dest) > 10000


def fetch_image(url, dest):
    req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0"})
    with urllib.request.urlopen(req, timeout=30) as r, open(dest, "wb") as f:
        f.write(r.read())
    return os.path.getsize(dest) > 2000


def main():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("refs", nargs="?", help="JSON from JS_COLLECT")
    p.add_argument("--out", help="output folder")
    p.add_argument("--max", type=int, default=12, help="max videos and max images (each)")
    p.add_argument("--print-js", action="store_true")
    args = p.parse_args()
    if args.print_js:
        print(JS_COLLECT)
        return
    if not (args.refs and args.out):
        p.error("refs and --out are required")
    with open(args.refs, encoding="utf-8") as f:
        data = json.load(f)
    if isinstance(data, str):
        data = json.loads(data)
    os.makedirs(args.out, exist_ok=True)
    got = []
    for i, url in enumerate(data.get("videos", [])[: args.max], 1):
        dest = os.path.join(args.out, "v%02d.mp4" % i)
        ok = fetch_video(url, dest)
        print("video %02d %s" % (i, "ok" if ok else "FAILED"))
        if ok:
            got.append(dest)
            subprocess.run([sys.executable, os.path.join(HERE, "contact_sheet.py"), dest, "--every", "1",
                            "--width", "160", "--cols", "11", "--out", os.path.join(args.out, "sheet_v%02d.png" % i)])
    for i, url in enumerate(data.get("images", [])[: args.max], 1):
        dest = os.path.join(args.out, "i%02d.jpg" % i)
        try:
            print("image %02d %s" % (i, "ok" if fetch_image(url, dest) else "too small"))
        except Exception as e:  # network/filtering errors are expected on some pins
            print("image %02d FAILED %s" % (i, e))
    if got:
        subprocess.run([sys.executable, os.path.join(HERE, "ref_analyze.py"), *got,
                        "--json", os.path.join(args.out, "analysis.json")])
    with open(os.path.join(args.out, "sources.json"), "w", encoding="utf-8") as f:
        json.dump(data, f, indent=1)


if __name__ == "__main__":
    main()
