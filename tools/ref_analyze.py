"""Turn a reference video into numbers: cut rhythm, shot lengths, palette, brightness.

Usage:
  py -3.12 tools/ref_analyze.py VIDEO [VIDEO ...] [--scene 0.3] [--colors 6] [--json out.json]

Prints one block per video. Cut detection = ffmpeg scene score > --scene (0.3 default; lower it
for soft transitions). Palette = median-cut over frames sampled every 0.5 s, background-heavy
colours first. Needs ffmpeg/ffprobe on PATH and Pillow.
"""
import argparse
import json
import os
import re
import subprocess
import tempfile

from studio_tmp import make_tmp, drop_tmp
from PIL import Image, ImageStat


def probe(path):
    out = subprocess.run(["ffprobe", "-v", "quiet", "-print_format", "json", "-show_streams", "-show_format", path],
                         capture_output=True, check=True, text=True).stdout
    data = json.loads(out)
    v = next(s for s in data["streams"] if s["codec_type"] == "video")
    num, den = v.get("r_frame_rate", "30/1").split("/")
    return float(data["format"]["duration"]), float(num) / float(den), int(v["width"]), int(v["height"])


def cuts(path, threshold):
    err = subprocess.run(["ffmpeg", "-hide_banner", "-i", path, "-vf",
                          "select='gt(scene,%s)',showinfo" % threshold, "-an", "-f", "null", "-"],
                         capture_output=True, text=True).stderr
    return [round(float(t), 3) for t in re.findall(r"pts_time:([0-9.]+)", err)]


def palette(path, n_colors, step=0.5):
    tmp = make_tmp("refa_")
    subprocess.run(["ffmpeg", "-v", "error", "-i", path, "-vf", "fps=%s,scale=160:-2" % (1 / step),
                    os.path.join(tmp, "%04d.png")], check=True)
    frames = [Image.open(os.path.join(tmp, f)).convert("RGB") for f in sorted(os.listdir(tmp))]
    w, h = frames[0].size
    strip = Image.new("RGB", (w, h * len(frames)))
    for i, f in enumerate(frames):
        strip.paste(f, (0, i * h))
    q = strip.quantize(colors=n_colors, method=Image.MEDIANCUT)
    pal = q.getpalette()[: n_colors * 3]
    counts = sorted(q.getcolors(), reverse=True)
    total = sum(c for c, _ in counts)
    cols = [("#%02x%02x%02x" % tuple(pal[i * 3:i * 3 + 3]), round(100.0 * c / total, 1)) for c, i in counts]
    lum = [ImageStat.Stat(f.convert("L")).mean[0] for f in frames]
    return cols, round(sum(lum) / len(lum)), len(frames)


def analyze(path, args):
    duration, fps, w, h = probe(path)
    c = cuts(path, args.scene)
    bounds = [0.0] + c + [duration]
    shots = [round(b - a, 2) for a, b in zip(bounds, bounds[1:]) if b - a > 0.04]
    cols, lum, _ = palette(path, args.colors)
    shots_sorted = sorted(shots)
    return {
        "file": os.path.basename(path), "size": "%dx%d" % (w, h), "fps": round(fps, 3),
        "duration": round(duration, 2), "cuts": len(c), "cut_times": c,
        "shots": len(shots), "avg_shot_s": round(sum(shots) / len(shots), 2),
        "median_shot_s": shots_sorted[len(shots_sorted) // 2],
        "cuts_per_min": round(60.0 * len(c) / duration, 1),
        "palette": cols, "mean_luma_0_255": lum,
    }


def main():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("videos", nargs="+")
    p.add_argument("--scene", type=float, default=0.3)
    p.add_argument("--colors", type=int, default=6)
    p.add_argument("--json")
    args = p.parse_args()
    results = []
    for v in args.videos:
        r = analyze(v, args)
        results.append(r)
        print("%s  %s @%sfps  %.1fs  shots=%d avg=%.2fs median=%.2fs  cuts/min=%.0f  luma=%d"
              % (r["file"], r["size"], r["fps"], r["duration"], r["shots"], r["avg_shot_s"],
                 r["median_shot_s"], r["cuts_per_min"], r["mean_luma_0_255"]))
        print("   palette: " + "  ".join("%s %s%%" % c for c in r["palette"]))
    if args.json:
        with open(args.json, "w", encoding="utf-8") as f:
            json.dump(results, f, indent=1)


if __name__ == "__main__":
    main()
