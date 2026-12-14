"""Instagram Reels re-encode simulator and visual quality inspector.

Usage:
  python tools/ig_preview.py master.mp4
  python tools/ig_preview.py master.mp4 --times 3,10,26
  python tools/ig_preview.py master.mp4 --auto 6

Simulates Instagram re-encoding (1080p ~3.5 Mbit/s + 720p ~2 Mbit/s,
x264 medium, VBV-capped), computes per-frame SSIM across the whole clip
and Sobel edge-energy retention ratios on selected frames, and writes
side-by-side PNGs (Master | IG 1080 | IG 720) to <name>_igpreview/.
"""
import argparse
import json
import os
import re
import subprocess
import sys
import time

import cv2
import numpy as np
from PIL import Image, ImageDraw, ImageFont

from studio_tmp import make_tmp, drop_tmp


def probe_video(path):
    out = subprocess.run(
        ["ffprobe", "-v", "quiet", "-print_format", "json", "-show_streams", "-show_format", path],
        capture_output=True, check=True, text=True, encoding="utf-8", errors="replace",
    ).stdout
    data = json.loads(out)
    v = next(s for s in data["streams"] if s["codec_type"] == "video")
    num, den = v.get("r_frame_rate", "30/1").split("/")
    fps = float(num) / float(den)
    duration = float(data["format"].get("duration") or v.get("duration"))
    n_frames = int(v.get("nb_frames") or round(duration * fps))
    mbps = int(v.get("bit_rate") or data["format"].get("bit_rate") or 0) / 1e6
    return {
        "width": int(v["width"]),
        "height": int(v["height"]),
        "fps": fps,
        "duration": duration,
        "nb_frames": n_frames,
        "mbps": mbps,
        "size_mb": os.path.getsize(path) / (1024.0 * 1024.0),
    }


def encode_variants(master_path, out_dir):
    p1080 = os.path.join(out_dir, "ig_1080p.mp4")
    p720 = os.path.join(out_dir, "ig_720p.mp4")
    common = [
        "-c:v", "libx264", "-preset", "medium", "-profile:v", "high",
        "-pix_fmt", "yuv420p", "-g", "60",
        "-colorspace", "bt709", "-color_primaries", "bt709", "-color_trc", "bt709", "-color_range", "tv",
        "-an", "-movflags", "+faststart",
    ]
    cmd1080 = [
        "ffmpeg", "-v", "error", "-y", "-i", master_path,
        *common, "-level:v", "4.1",
        "-b:v", "3500k", "-maxrate", "3850k", "-bufsize", "7000k",
        p1080,
    ]
    cmd720 = [
        "ffmpeg", "-v", "error", "-y", "-i", master_path,
        "-vf", "scale=720:1280:flags=bicubic",
        *common, "-level:v", "3.1",
        "-b:v", "2000k", "-maxrate", "2200k", "-bufsize", "4000k",
        p720,
    ]
    subprocess.run(cmd1080, check=True)
    subprocess.run(cmd720, check=True)
    return p1080, p720


def run_ssim(variant_path, master_path, tmp_dir, log_name, scale_to=None):
    if scale_to:
        w, h = scale_to
        lavfi = f"[0:v]scale={w}:{h}:flags=bicubic[s];[s][1:v]ssim=stats_file={log_name}"
    else:
        lavfi = f"[0:v][1:v]ssim=stats_file={log_name}"
    cmd = ["ffmpeg", "-v", "error", "-i", variant_path, "-i", master_path, "-lavfi", lavfi, "-f", "null", "-"]
    subprocess.run(cmd, check=True, cwd=tmp_dir)
    scores = []
    with open(os.path.join(tmp_dir, log_name), "r", encoding="utf-8") as f:
        for line in f:
            m = re.search(r"\bAll:([0-9.]+)", line)
            if m:
                scores.append(float(m.group(1)))
    return scores


def select_auto_candidates(ssim_1080, ssim_720, fps, n_pick, min_gap_s):
    n = min(len(ssim_1080), len(ssim_720))
    losses = [(0.5 * (1.0 - ssim_1080[i]) + 0.5 * (1.0 - ssim_720[i]), i) for i in range(n)]
    losses.sort(reverse=True)
    min_gap_frames = max(1, int(round(min_gap_s * fps)))
    pool_limit = min(n, n_pick * 3)
    picked = []
    for _, idx in losses:
        if all(abs(idx - p) >= min_gap_frames for p in picked):
            picked.append(idx)
            if len(picked) >= pool_limit:
                break
    return picked


def extract_frames(video_path, indices, tmp_dir, tag, scale_to=None):
    if not indices:
        return {}
    sorted_idx = sorted(set(indices))
    expr = "+".join(f"eq(n,{i})" for i in sorted_idx)
    vf = f"select='{expr}',setpts=N/TB"
    if scale_to:
        vf += f",scale={scale_to[0]}:{scale_to[1]}:flags=bicubic"
    pattern = os.path.join(tmp_dir, f"{tag}_%04d.png")
    cmd = [
        "ffmpeg", "-v", "error", "-y", "-i", video_path,
        "-vf", vf, "-fps_mode", "passthrough", pattern,
    ]
    subprocess.run(cmd, check=True)
    out = {}
    for k, idx in enumerate(sorted_idx, start=1):
        p = os.path.join(tmp_dir, f"{tag}_{k:04d}.png")
        if not os.path.exists(p):
            raise RuntimeError(f"Expected extracted frame {p} (frame {idx}) not found")
        out[idx] = p
    return out


def frame_stats(png_path):
    img = cv2.imread(png_path, cv2.IMREAD_COLOR)
    if img is None:
        raise RuntimeError(f"Failed to read {png_path}")
    gray = cv2.cvtColor(img, cv2.COLOR_BGR2GRAY).astype(np.float32)
    gx = cv2.Sobel(gray, cv2.CV_32F, 1, 0, ksize=3)
    gy = cv2.Sobel(gray, cv2.CV_32F, 0, 1, ksize=3)
    edge_energy = float(np.mean(np.hypot(gx, gy)))
    mean_luma = float(np.mean(gray))
    return mean_luma, edge_energy


def load_font(size=26):
    for p in ("C:/Windows/Fonts/consolab.ttf", "C:/Windows/Fonts/consola.ttf"):
        if os.path.exists(p):
            try:
                return ImageFont.truetype(p, size)
            except OSError:
                pass
    return ImageFont.load_default()


def render_side_by_side(out_png, m_path, p1080_path, p720_path, meta, font):
    im_m = Image.open(m_path).convert("RGB")
    im_1080 = Image.open(p1080_path).convert("RGB")
    im_720 = Image.open(p720_path).convert("RGB")
    w, h = im_m.size
    gap = 8
    header_h = 64
    canvas = Image.new("RGB", (w * 3 + gap * 2, h + header_h), (18, 18, 18))
    canvas.paste(im_m, (0, header_h))
    canvas.paste(im_1080, (w + gap, header_h))
    canvas.paste(im_720, ((w + gap) * 2, header_h))

    draw = ImageDraw.Draw(canvas)
    t_str = f"t={meta['time_s']:.2f}s (f{meta['frame']})"
    h1 = f"MASTER  {t_str}  {w}x{h}  {meta['master_mbps']:.1f}M"
    f1080 = "  LOW" if meta["ssim_1080"] < 0.92 else ""
    f720 = "  LOW" if meta["ssim_720"] < 0.92 else ""
    h2 = f"IG 1080p ({meta['ig1080_mbps']:.2f}M)  SSIM={meta['ssim_1080']:.4f}  Edge={meta['edge_1080']:.3f}{f1080}"
    h3 = f"IG 720p ({meta['ig720_mbps']:.2f}M)  SSIM={meta['ssim_720']:.4f}  Edge={meta['edge_720']:.3f}{f720}"

    c1 = (235, 235, 235)
    c2 = (255, 90, 90) if meta["ssim_1080"] < 0.92 else (190, 235, 190)
    c3 = (255, 90, 90) if meta["ssim_720"] < 0.92 else (190, 235, 190)

    draw.text((16, 18), h1, fill=c1, font=font)
    draw.text((w + gap + 16, 18), h2, fill=c2, font=font)
    draw.text(((w + gap) * 2 + 16, 18), h3, fill=c3, font=font)
    canvas.save(out_png)


def main():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("master", help="Master MP4 path")
    p.add_argument("--times", help="Comma-separated timestamps in seconds (e.g. 3,10,26)")
    p.add_argument("--auto", type=int, default=None, help="Pick N frames with worst SSIM loss (default 6 if --times not given)")
    p.add_argument("--min-gap", type=float, default=2.0, help="Minimum seconds between --auto picks (default 2.0)")
    p.add_argument("--out-dir", help="Output folder (default: <master_dir>/<master_stem>_igpreview/)")
    args = p.parse_args()

    master_path = os.path.abspath(args.master)
    if args.out_dir:
        out_dir = os.path.abspath(args.out_dir)
    else:
        parent = os.path.dirname(master_path)
        stem = os.path.splitext(os.path.basename(master_path))[0]
        out_dir = os.path.join(parent, f"{stem}_igpreview")
    os.makedirs(out_dir, exist_ok=True)

    auto_n = args.auto if args.auto is not None else (0 if args.times else 6)
    m_info = probe_video(master_path)
    fps = m_info["fps"]
    w, h = m_info["width"], m_info["height"]

    t0 = time.time()
    p1080, p720 = encode_variants(master_path, out_dir)
    v1080_info = probe_video(p1080)
    v720_info = probe_video(p720)
    print(
        f"Simulated IG encodes in {time.time() - t0:.2f}s: "
        f"1080p={v1080_info['mbps']:.2f} Mbit/s ({v1080_info['size_mb']:.2f} MiB), "
        f"720p={v720_info['mbps']:.2f} Mbit/s ({v720_info['size_mb']:.2f} MiB)"
    )

    tmp_dir = make_tmp("igp_")
    try:
        ssim_1080 = run_ssim(p1080, master_path, tmp_dir, "ssim_1080.log")
        ssim_720 = run_ssim(p720, master_path, tmp_dir, "ssim_720.log", scale_to=(w, h))
        n_frames = min(len(ssim_1080), len(ssim_720))
        if n_frames == 0:
            raise RuntimeError("No SSIM frame metrics collected")

        explicit_idx = []
        if args.times:
            for tok in args.times.split(","):
                tok = tok.strip()
                if tok:
                    idx = max(0, min(n_frames - 1, int(round(float(tok) * fps))))
                    if idx not in explicit_idx:
                        explicit_idx.append(idx)

        auto_candidates = select_auto_candidates(ssim_1080, ssim_720, fps, auto_n, args.min_gap) if auto_n > 0 else []
        all_idx = sorted(set(explicit_idx) | set(auto_candidates))

        m_pngs = extract_frames(master_path, all_idx, tmp_dir, "m")
        p1080_pngs = extract_frames(p1080, all_idx, tmp_dir, "v1080")
        p720_pngs = extract_frames(p720, all_idx, tmp_dir, "v720", scale_to=(w, h))

        metrics_by_idx = {}
        for idx in all_idx:
            mean_luma, e_m = frame_stats(m_pngs[idx])
            _, e_1080 = frame_stats(p1080_pngs[idx])
            _, e_720 = frame_stats(p720_pngs[idx])
            metrics_by_idx[idx] = {
                "frame": idx,
                "time_s": round(idx / fps, 3),
                "mean_luma": round(mean_luma, 2),
                "master_edge": round(e_m, 3),
                "ssim_1080": ssim_1080[idx],
                "edge_1080": e_1080 / max(e_m, 1e-6),
                "ssim_720": ssim_720[idx],
                "edge_720": e_720 / max(e_m, 1e-6),
                "loss": 0.5 * (1.0 - ssim_1080[idx]) + 0.5 * (1.0 - ssim_720[idx]),
            }

        selected_auto = []
        for idx in auto_candidates:
            st = metrics_by_idx[idx]
            if st["mean_luma"] < 8.0 or st["master_edge"] < 1.0:
                continue
            selected_auto.append(idx)
            if len(selected_auto) >= auto_n:
                break
        if len(selected_auto) < auto_n:
            for idx in auto_candidates:
                if idx not in selected_auto:
                    selected_auto.append(idx)
                    if len(selected_auto) >= auto_n:
                        break

        final_idx = list(explicit_idx)
        for idx in selected_auto:
            if idx not in final_idx:
                final_idx.append(idx)

        font = load_font(26)
        rows = []
        for idx in final_idx:
            st = metrics_by_idx[idx]
            flags = []
            if st["ssim_1080"] < 0.92:
                flags.append("1080")
            if st["ssim_720"] < 0.92:
                flags.append("720")
            flag_str = f"LOW_SSIM({','.join(flags)})" if flags else "OK"
            png_name = f"t{st['time_s']:06.2f}s_f{idx:05d}.png"
            out_png = os.path.join(out_dir, png_name)
            render_side_by_side(
                out_png, m_pngs[idx], p1080_pngs[idx], p720_pngs[idx],
                {
                    **st,
                    "master_mbps": m_info["mbps"],
                    "ig1080_mbps": v1080_info["mbps"],
                    "ig720_mbps": v720_info["mbps"],
                },
                font,
            )
            rows.append({**st, "flag": flag_str, "png": png_name, "source": "explicit" if idx in explicit_idx else "auto"})

        rows.sort(key=lambda r: r["loss"], reverse=True)

        a1080 = np.array(ssim_1080[:n_frames], dtype=np.float64)
        a720 = np.array(ssim_720[:n_frames], dtype=np.float64)
        summary = {
            "master": master_path,
            "master_mbps": round(m_info["mbps"], 3),
            "ig_1080p_mbps": round(v1080_info["mbps"], 3),
            "ig_720p_mbps": round(v720_info["mbps"], 3),
            "frames_analyzed": n_frames,
            "ssim_1080_mean": round(float(np.mean(a1080)), 5),
            "ssim_1080_p05": round(float(np.percentile(a1080, 5)), 5),
            "ssim_1080_min": round(float(np.min(a1080)), 5),
            "ssim_1080_below_092_count": int(np.sum(a1080 < 0.92)),
            "ssim_720_mean": round(float(np.mean(a720)), 5),
            "ssim_720_p05": round(float(np.percentile(a720, 5)), 5),
            "ssim_720_min": round(float(np.min(a720)), 5),
            "ssim_720_below_092_count": int(np.sum(a720 < 0.92)),
            "frames": rows,
        }
        with open(os.path.join(out_dir, "metrics.json"), "w", encoding="utf-8") as f:
            json.dump(summary, f, indent=2)

        print(
            f"\nAll-frame SSIM ({n_frames} frames): "
            f"1080p mean={summary['ssim_1080_mean']:.4f} p05={summary['ssim_1080_p05']:.4f} min={summary['ssim_1080_min']:.4f} (<0.92: {summary['ssim_1080_below_092_count']}) | "
            f"720p mean={summary['ssim_720_mean']:.4f} p05={summary['ssim_720_p05']:.4f} min={summary['ssim_720_min']:.4f} (<0.92: {summary['ssim_720_below_092_count']})"
        )
        print(f"Output folder: {out_dir}")
        print(f"{'rank':>4}  {'time':>7}  {'frame':>6}  {'SSIM_1080':>9}  {'Edge_1080':>9}  {'SSIM_720':>8}  {'Edge_720':>8}  {'flag':<18}  {'png'}")
        for rank, r in enumerate(rows, start=1):
            print(
                f"{rank:>4}  {r['time_s']:>6.2f}s  {r['frame']:>6}  "
                f"{r['ssim_1080']:>9.4f}  {r['edge_1080']:>9.3f}  "
                f"{r['ssim_720']:>8.4f}  {r['edge_720']:>8.3f}  "
                f"{r['flag']:<18}  {r['png']}"
            )
    finally:
        drop_tmp(tmp_dir)


if __name__ == "__main__":
    main()
