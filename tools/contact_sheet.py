"""Contact sheet + loop check for rendered videos (our "eyes" before final render).

Usage:
  python tools/contact_sheet.py VIDEO                      # 1 frame per second
  python tools/contact_sheet.py VIDEO --every 0.5          # 1 frame every 0.5 s
  python tools/contact_sheet.py VIDEO --bpm 120            # 1 frame per beat
  python tools/contact_sheet.py VIDEO --times 0,1.2,3.5    # explicit timestamps
  python tools/contact_sheet.py VIDEO --loop-check         # first vs last frame pixel diff

Writes VIDEO.contact.png next to the video (or --out). Needs ffmpeg/ffprobe on PATH and Pillow.
"""
import argparse
import json
import os
import subprocess
import sys
import tempfile

from studio_tmp import make_tmp, drop_tmp
from PIL import Image, ImageChops, ImageDraw, ImageFont, ImageStat


def probe_all(path):
    out = subprocess.run(
        ["ffprobe", "-v", "quiet", "-print_format", "json", "-show_streams", "-show_format", path],
        capture_output=True, check=True, text=True).stdout
    data = json.loads(out)
    video = next(s for s in data["streams"] if s["codec_type"] == "video")
    num, den = video.get("r_frame_rate", "30/1").split("/")
    fps = float(num) / float(den)
    duration = float(data["format"].get("duration") or video.get("duration"))
    nb_frames = int(video.get("nb_frames") or round(duration * fps))
    bitrate_bps = int(video.get("bit_rate") or data["format"].get("bit_rate") or 0)
    meta = {
        "bitrate_mbps": bitrate_bps / 1e6,
        "color_primaries": video.get("color_primaries") or "unknown",
        "pix_fmt": video.get("pix_fmt") or "unknown",
    }
    return duration, fps, nb_frames, meta


def probe(path):
    duration, fps, nb_frames, _ = probe_all(path)
    return duration, fps, nb_frames


def grab(path, t, dest, frame_index=None):
    if frame_index is not None:
        # exact frame by index (used for loop check)
        cmd = ["ffmpeg", "-v", "error", "-y", "-i", path, "-vf", "select=eq(n\\,%d)" % frame_index,
               "-vsync", "0", "-frames:v", "1", dest]
    else:
        cmd = ["ffmpeg", "-v", "error", "-y", "-ss", "%.3f" % t, "-i", path, "-frames:v", "1", dest]
    subprocess.run(cmd, check=True)
    if not os.path.exists(dest):  # timestamp past the last decodable frame
        return None
    return Image.open(dest).convert("RGB")


def timestamps(args, duration):
    if args.times:
        return [float(x) for x in args.times.split(",")]
    step = 60.0 / args.bpm if args.bpm else args.every
    ts, t = [], 0.0
    while t < duration - 1e-3:
        ts.append(round(t, 3))
        t += step
    return ts


def centre_flat_ratio(im, std_thresh=5.0):
    """Fraction of 12x15 grid tiles in the 4:5 (1080x1350) centre crop that are flat/near-uniform."""
    w, h = im.size
    if h >= w:
        cw = w
        ch = min(h, int(round(w * 1350 / 1080)))
    else:
        ch = h
        cw = min(w, int(round(h * 1080 / 1350)))
    x0 = (w - cw) // 2
    y0 = (h - ch) // 2
    crop = im.crop((x0, y0, x0 + cw, y0 + ch)).resize((216, 270), Image.BILINEAR)
    flat = 0
    for r in range(15):
        for c in range(12):
            tile = crop.crop((c * 18, r * 18, (c + 1) * 18, (r + 1) * 18))
            if max(ImageStat.Stat(tile).stddev) < std_thresh:
                flat += 1
    return flat / 180.0


def contact_sheet(args):
    duration, fps, _, meta = probe_all(args.video)
    ts = timestamps(args, duration)
    tmp = make_tmp("cms_")
    try:
        grabbed = [(t, grab(args.video, t, os.path.join(tmp, "%04d.png" % i))) for i, t in enumerate(ts)]
    finally:
        drop_tmp(tmp)
    ts = [t for t, im in grabbed if im is not None]
    frames = [im for _, im in grabbed if im is not None]

    blacks = [max(im.getextrema(), key=lambda e: e[1])[1] < 8 for im in frames]
    flat_ratios = [0.0 if b else centre_flat_ratio(im) for b, im in zip(blacks, frames)]
    empty_flagged = set()
    empty_ranges = []
    run_start = None
    for i in range(len(frames) + 1):
        hit = i < len(frames) and not blacks[i] and flat_ratios[i] > 0.50
        if hit and run_start is None:
            run_start = i
        elif not hit and run_start is not None:
            if ts[i - 1] - ts[run_start] > 1.5 + 1e-9:
                empty_flagged.update(range(run_start, i))
                empty_ranges.append((ts[run_start], ts[i - 1]))
            run_start = None

    thumb_w = args.width
    w0, h0 = frames[0].size
    thumb_h = int(h0 * thumb_w / w0)
    cols = args.cols or min(len(frames), 6 if w0 >= h0 else 8)
    rows = (len(frames) + cols - 1) // cols
    label_h, pad = 22, 6
    sheet = Image.new("RGB", (cols * (thumb_w + pad) + pad, rows * (thumb_h + label_h + pad) + pad), (24, 24, 24))
    draw = ImageDraw.Draw(sheet)
    font = ImageFont.load_default()
    for i, (t, im) in enumerate(zip(ts, frames)):
        x = pad + (i % cols) * (thumb_w + pad)
        y = pad + (i // cols) * (thumb_h + label_h + pad)
        sheet.paste(im.resize((thumb_w, thumb_h), Image.LANCZOS), (x, y + label_h))
        if blacks[i]:
            suffix, fill = "  BLACK", (255, 80, 80)
        elif i in empty_flagged:
            suffix, fill = "  EMPTY %d%%" % round(flat_ratios[i] * 100), (255, 190, 60)
        else:
            suffix, fill = "", (230, 230, 230)
        label = "%.2fs  f%d%s" % (t, round(t * fps), suffix)
        draw.text((x + 2, y + 5), label, fill=fill, font=font)

    out = args.out or os.path.splitext(args.video)[0] + ".contact.png"
    sheet.save(out)
    print("contact sheet: %s  (%d frames, %.2fs, %.3f fps)" % (out, len(frames), duration, fps))
    ranges_str = ", ".join("%.2f-%.2fs" % (a, b) for a, b in empty_ranges) if empty_ranges else "none"
    print("frames: black=%d  half-empty(>1.5s)=%d (%s)" % (sum(blacks), len(empty_flagged), ranges_str))
    br = meta["bitrate_mbps"]
    cp = meta["color_primaries"]
    pf = meta["pix_fmt"]
    br_ok = 15.0 <= br <= 25.0
    cp_ok = cp == "bt709"
    pf_ok = pf == "yuv420p"
    spec_ok = br_ok and cp_ok and pf_ok
    print("spec: %s  bitrate=%.2f Mbit/s [%s 15-25]  primaries=%s [%s bt709]  pix_fmt=%s [%s yuv420p]"
          % ("PASS" if spec_ok else "FAIL", br, "PASS" if br_ok else "FAIL",
             cp, "PASS" if cp_ok else "FAIL", pf, "PASS" if pf_ok else "FAIL"))


def loop_check(args):
    _, _, n = probe(args.video)
    tmp = make_tmp("cms_")
    first = grab(args.video, 0, os.path.join(tmp, "first.png"), frame_index=0)
    last = grab(args.video, 0, os.path.join(tmp, "last.png"), frame_index=n - 1)
    diff = ImageChops.difference(first, last)
    hist = diff.convert("L").histogram()
    total = first.size[0] * first.size[1]
    changed = sum(hist[args.tolerance + 1:])
    max_diff = max(e[1] for e in diff.getextrema())
    ok = changed == 0
    print("loop check: %s  frames=%d  changed_pixels=%d (%.4f%%)  max_channel_diff=%d  tolerance=%d"
          % ("PASS" if ok else "FAIL", n, changed, 100.0 * changed / total, max_diff, args.tolerance))
    return 0 if ok else 1


def main():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("video")
    p.add_argument("--every", type=float, default=1.0, help="seconds between frames (default 1)")
    p.add_argument("--bpm", type=float, help="one frame per beat at this tempo")
    p.add_argument("--times", help="comma-separated timestamps in seconds")
    p.add_argument("--width", type=int, default=320, help="thumbnail width (default 320)")
    p.add_argument("--cols", type=int, help="columns (default 6 landscape / 8 portrait)")
    p.add_argument("--out", help="output PNG path")
    p.add_argument("--loop-check", action="store_true", help="compare first and last frame instead")
    p.add_argument("--tolerance", type=int, default=2, help="per-pixel luma diff ignored (codec noise)")
    args = p.parse_args()
    if args.loop_check:
        sys.exit(loop_check(args))
    contact_sheet(args)


if __name__ == "__main__":
    main()
