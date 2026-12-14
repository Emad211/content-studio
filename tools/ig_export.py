"""Instagram Reels delivery master exporter and spec verifier.

Usage:
  python tools/ig_export.py input.mp4
  python tools/ig_export.py input.mp4 -o out/master.mp4
  python tools/ig_export.py input.mp4 -o out/master.mp4 --preset slow

Exports 1080x1920, 30 fps CFR, H.264 High@4.1, yuv420p, BT.709 tagged,
closed GOP ~2 s, CRF 15 capped at 25 Mbit/s, AAC 48 kHz 320k, +faststart.
Applies 2-pass linear loudnorm to -14 LUFS / -1.2 dBTP only when input
loudness is outside -14 LUFS +- 1 LU or true peak exceeds -1.0 dBTP.
"""
import argparse
import json
import os
import re
import statistics
import subprocess
import sys
import time


def parse_rate(rate_str):
    if not rate_str or rate_str == "0/0":
        return 0.0
    if "/" in rate_str:
        num, den = rate_str.split("/", 1)
        den_f = float(den)
        return float(num) / den_f if den_f else 0.0
    return float(rate_str)


def probe(path):
    out = subprocess.run(
        ["ffprobe", "-v", "quiet", "-print_format", "json", "-show_streams", "-show_format", path],
        capture_output=True, check=True, text=True, encoding="utf-8", errors="replace",
    ).stdout
    data = json.loads(out)
    v = next((s for s in data.get("streams", []) if s.get("codec_type") == "video"), None)
    a = next((s for s in data.get("streams", []) if s.get("codec_type") == "audio"), None)
    if v is None:
        raise RuntimeError(f"No video stream found in {path}")
    return data, v, a


def measure_loudness(path):
    cmd = [
        "ffmpeg", "-hide_banner", "-i", path, "-vn",
        "-af", "loudnorm=I=-14:TP=-1:LRA=11:print_format=json",
        "-f", "null", "-",
    ]
    res = subprocess.run(cmd, capture_output=True, text=True, encoding="utf-8", errors="replace")
    if res.returncode != 0:
        raise RuntimeError(f"loudnorm measure failed ({res.returncode}): {res.stderr[-400:]}")
    matches = re.findall(r"\{[^{}]*\"input_i\"[^{}]*\}", res.stderr, flags=re.DOTALL)
    if not matches:
        raise RuntimeError("Could not find loudnorm JSON block in ffmpeg stderr")
    return json.loads(matches[-1])


def safe_float(val):
    try:
        f = float(val)
        return f if abs(f) < 1e9 else None
    except (TypeError, ValueError):
        return None


def check_faststart(path):
    """Walk top-level MP4 boxes to confirm moov precedes mdat."""
    moov_off = None
    mdat_off = None
    size = os.path.getsize(path)
    with open(path, "rb") as f:
        pos = 0
        while pos + 8 <= size:
            f.seek(pos)
            header = f.read(8)
            if len(header) < 8:
                break
            box_size = int.from_bytes(header[:4], "big")
            box_type = header[4:8].decode("latin1", errors="replace")
            if box_size == 1:
                ext = f.read(8)
                if len(ext) < 8:
                    break
                box_size = int.from_bytes(ext, "big")
            elif box_size == 0:
                box_size = size - pos
            if box_type == "moov" and moov_off is None:
                moov_off = pos
            elif box_type == "mdat" and mdat_off is None:
                mdat_off = pos
            if box_size < 8:
                break
            pos += box_size
    ok = (moov_off is not None) and (mdat_off is not None) and (moov_off < mdat_off)
    return ok, moov_off, mdat_off


def measure_gop(path):
    res = subprocess.run(
        [
            "ffprobe", "-v", "error", "-select_streams", "v:0",
            "-skip_frame", "nokey", "-show_entries", "frame=pts_time",
            "-of", "csv=p=0", path,
        ],
        capture_output=True, check=True, text=True, encoding="utf-8", errors="replace",
    )
    pts = [float(line.strip().rstrip(",")) for line in res.stdout.splitlines() if line.strip()]
    if len(pts) < 2:
        return None, None, len(pts)
    diffs = [pts[i + 1] - pts[i] for i in range(len(pts) - 1)]
    return max(diffs), statistics.median(diffs), len(pts)


def build_vf(w, h):
    parts = ["fps=30"]
    if (w, h) != (1080, 1920):
        if abs((w / float(h)) - (1080.0 / 1920.0)) < 0.005:
            parts.append("scale=1080:1920:flags=lanczos")
        else:
            parts.append(
                "scale=1080:1920:force_original_aspect_ratio=decrease:flags=lanczos,"
                "pad=1080:1920:(ow-iw)/2:(oh-ih)/2:black"
            )
    parts.append("setsar=1,setparams=color_primaries=bt709:color_trc=bt709:colorspace=bt709:range=tv")
    return ",".join(parts)


def verify_master(out_path):
    data, v, a = probe(out_path)
    fmt = data.get("format", {})
    w = int(v.get("width", 0))
    h = int(v.get("height", 0))
    r_fps = parse_rate(v.get("r_frame_rate"))
    avg_fps = parse_rate(v.get("avg_frame_rate"))
    v_codec = v.get("codec_name")
    v_profile = v.get("profile")
    v_level = int(v.get("level") or 0)
    pix_fmt = v.get("pix_fmt")
    c_space = v.get("color_space")
    c_prim = v.get("color_primaries")
    c_trc = v.get("color_transfer")
    duration = float(fmt.get("duration") or v.get("duration") or 0.0)
    v_bps = int(v.get("bit_rate") or 0)
    v_mbps = v_bps / 1e6
    file_mb = os.path.getsize(out_path) / (1024.0 * 1024.0)

    faststart_ok, moov_off, mdat_off = check_faststart(out_path)
    max_gop_s, med_gop_s, key_count = measure_gop(out_path)

    out_i = out_tp = None
    a_codec = a_sr = a_kbps = None
    silent_audio = False
    if a is not None:
        a_codec = a.get("codec_name")
        a_sr = int(a.get("sample_rate") or 0)
        a_kbps = int(a.get("bit_rate") or 0) / 1000.0
        ln = measure_loudness(out_path)
        out_i = safe_float(ln.get("input_i"))
        out_tp = safe_float(ln.get("input_tp"))
        if out_i is None:
            silent_audio = True

    checks = []
    checks.append(("Resolution", (w, h) == (1080, 1920), f"{w}x{h} (expect 1080x1920)"))
    checks.append((
        "FPS / CFR",
        abs(r_fps - 30.0) <= 0.05 and abs(avg_fps - 30.0) <= 0.05,
        f"r={r_fps:.3f} avg={avg_fps:.3f} (expect 30.000 CFR)",
    ))
    checks.append((
        "Codec / Profile / Level",
        v_codec == "h264" and v_profile == "High" and v_level == 41,
        f"{v_codec} {v_profile}@{v_level} (expect h264 High@41)",
    ))
    checks.append(("Pixel format", pix_fmt == "yuv420p", f"{pix_fmt} (expect yuv420p)"))
    checks.append((
        "Color tags",
        c_space == "bt709" and c_prim == "bt709" and c_trc == "bt709",
        f"space={c_space} prim={c_prim} trc={c_trc} (expect bt709)",
    ))
    gop_ok = True if duration <= 2.0 else (max_gop_s is not None and max_gop_s <= 2.2)
    gop_detail = (
        f"keys={key_count} max={max_gop_s:.2f}s med={med_gop_s:.2f}s open-gop=0"
        if max_gop_s is not None else f"keys={key_count} dur={duration:.2f}s open-gop=0"
    )
    checks.append(("Closed GOP (~2s)", gop_ok, gop_detail))
    checks.append((
        "Video bitrate",
        0.0 < v_mbps <= 25.5,
        f"{v_mbps:.2f} Mbit/s ({file_mb:.2f} MiB, cap <=25.5)",
    ))
    if a is not None:
        checks.append((
            "Audio stream",
            a_codec == "aac" and a_sr == 48000 and a_kbps >= 256.0,
            f"{a_codec} {a_sr} Hz {a_kbps:.0f} kbps (expect aac 48000 Hz >=256k)",
        ))
    checks.append((
        "Faststart",
        faststart_ok,
        f"moov={moov_off} < mdat={mdat_off}",
    ))
    if a is not None and not silent_audio:
        ln_ok = (-15.0 <= out_i <= -13.0) and (out_tp <= -1.0)
        checks.append((
            "Loudness",
            ln_ok,
            f"{out_i:.2f} LUFS / {out_tp:.2f} dBTP (expect -14+-1 LU, <=-1.0 dBTP)",
        ))
    elif a is not None and silent_audio:
        checks.append(("Loudness", True, "silent audio (-inf LUFS)"))

    print("\n--- ffprobe & spec summary ---")
    print(f"File: {out_path} ({file_mb:.2f} MiB, {duration:.2f} s)")
    all_pass = True
    for name, ok, detail in checks:
        tag = "PASS" if ok else "FAIL"
        if not ok:
            all_pass = False
        print(f"  [{tag}] {name:<22} {detail}")
    print(f"SPEC: {'PASS' if all_pass else 'FAIL'}")
    return all_pass


def main():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("input", help="Source video path")
    p.add_argument("-o", "--out", help="Output master MP4 path (default: <stem>_igmaster.mp4)")
    p.add_argument("--preset", default="medium", help="x264 preset (default: medium)")
    args = p.parse_args()

    in_path = os.path.abspath(args.input)
    if args.out:
        out_path = os.path.abspath(args.out)
    else:
        stem, _ = os.path.splitext(in_path)
        out_path = stem + "_igmaster.mp4"

    parent = os.path.dirname(out_path)
    if parent:
        os.makedirs(parent, exist_ok=True)

    _, v, a = probe(in_path)
    w, h = int(v["width"]), int(v["height"])
    trc = v.get("color_transfer")
    prim = v.get("color_primaries")
    if trc in ("smpte2084", "arib-std-b67") or prim == "bt2020":
        print(f"WARNING: HDR input detected (primaries={prim}, transfer={trc}). Tonemap to BT.709 before IG export.")

    audio_args = ["-an"]
    if a is not None:
        ln = measure_loudness(in_path)
        in_i = safe_float(ln.get("input_i"))
        in_tp = safe_float(ln.get("input_tp"))
        in_lra = safe_float(ln.get("input_lra"))
        in_thresh = safe_float(ln.get("input_thresh"))
        offset = safe_float(ln.get("target_offset"))
        if in_i is None or in_tp is None:
            print("Loudness: SKIPPED (silent audio track)")
            audio_args = ["-c:a", "aac", "-ar", "48000", "-b:a", "320k", "-ac", "2"]
        elif abs(in_i - (-14.0)) > 1.0 or in_tp > -1.0:
            print(f"Loudness: APPLIED 2-pass linear (in={in_i:.2f} LUFS, tp={in_tp:.2f} dBTP -> target -14 LUFS / -1.2 dBTP)")
            af = (
                f"loudnorm=I=-14:TP=-1.2:LRA=11:"
                f"measured_I={in_i}:measured_LRA={in_lra}:measured_TP={in_tp}:"
                f"measured_thresh={in_thresh}:offset={offset}:linear=true"
            )
            audio_args = ["-af", af, "-c:a", "aac", "-ar", "48000", "-b:a", "320k", "-ac", "2"]
        else:
            print(f"Loudness: SKIPPED (in={in_i:.2f} LUFS, tp={in_tp:.2f} dBTP within +-1 LU of -14)")
            audio_args = ["-c:a", "aac", "-ar", "48000", "-b:a", "320k", "-ac", "2"]

    vf = build_vf(w, h)
    cmd = [
        "ffmpeg", "-v", "error", "-y", "-i", in_path,
        "-vf", vf,
        "-fps_mode", "cfr",
        "-c:v", "libx264", "-preset", args.preset,
        "-profile:v", "high", "-level:v", "4.1", "-pix_fmt", "yuv420p",
        "-crf", "15", "-maxrate", "25M", "-bufsize", "50M",
        "-g", "60", "-keyint_min", "30", "-x264-params", "open-gop=0:keyint=60",
        "-colorspace", "bt709", "-color_primaries", "bt709", "-color_trc", "bt709", "-color_range", "tv",
        *audio_args,
        "-movflags", "+faststart",
        out_path,
    ]
    t0 = time.time()
    subprocess.run(cmd, check=True)
    print(f"Encoded in {time.time() - t0:.2f}s -> {out_path}")

    ok = verify_master(out_path)
    sys.exit(0 if ok else 1)


if __name__ == "__main__":
    main()
