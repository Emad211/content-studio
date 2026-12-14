"""Render an edit decision list (edl.json) with ffmpeg: reorder/trim segments, reframe to vertical,
punch-in / slow drift, audio crossfades, two-pass loudness, HDR tonemapping, and CFR frame checks.
Moving a clip or changing a crop = editing one number.

Usage:  python tools/render_edl.py edl.json [--preview] [--nvenc] [--hdr {tonemap,stop}]
edl.json:
{ "source": "inbox/talk.mp4",            # path relative to the edl file
  "out": "out.mp4", "size": [1080,1920], "fps": 30,
  "hdr": "tonemap",                       # "tonemap" (default) or "stop"
  "segments": [                           # played in this order (hook first, then the rest)
    {"in": 12.4, "out": 15.2, "zoom": 1.0, "focus": [0.5,0.4], "drift": 0.0, "speed": 1.0, "label": "hook"},
    {"in": 0.8,  "out": 6.0,  "zoom": 1.15, "focus": [0.5,0.4], "drift": 0.03} ],
  "audio": {"lufs": -14, "tp": -1, "lra": 9, "fade": 0.03},
  "overlay": null }
zoom: 1.0 = widest 9:16 crop of a 16:9 source (or full frame of a vertical source); 1.15 = 15 % punch-in.
focus: [x,y] 0..1 centre of interest (face) in the SOURCE frame.  drift: extra zoom gained across the clip.
"""
import argparse, json, math, os, re, subprocess, sys, tempfile


def probe_video(path):
    r = subprocess.run(
        ["ffprobe", "-v", "error", "-select_streams", "v:0",
         "-show_entries", "stream=width,height,color_space,color_transfer,color_primaries,pix_fmt,r_frame_rate,duration",
         "-of", "json", path],
        capture_output=True, text=True, check=True,
    )
    streams = json.loads(r.stdout).get("streams", [])
    if not streams:
        raise RuntimeError(f"No video stream found in {path}")
    s = streams[0]
    return {
        "width": int(s["width"]),
        "height": int(s["height"]),
        "color_space": (s.get("color_space") or "unknown").lower(),
        "color_transfer": (s.get("color_transfer") or "unknown").lower(),
        "color_primaries": (s.get("color_primaries") or "unknown").lower(),
        "pix_fmt": (s.get("pix_fmt") or "unknown").lower(),
        "r_frame_rate": s.get("r_frame_rate") or "unknown",
        "duration": float(s["duration"]) if s.get("duration") else None,
    }


def detect_hdr(meta):
    cs = meta.get("color_space", "unknown")
    ct = meta.get("color_transfer", "unknown")
    cp = meta.get("color_primaries", "unknown")
    summary = f"primaries={cp}, transfer={ct}, space={cs}, pix_fmt={meta.get('pix_fmt', 'unknown')}"
    if ct == "smpte2084":
        return True, "pq", summary
    if ct == "arib-std-b67":
        return True, "hlg", summary
    if cp == "bt2020" or cs in ("bt2020nc", "bt2020c", "bt2020"):
        return True, "bt2020", summary
    return False, "sdr", summary


def build_hdr_filter(kind, meta):
    if kind in ("pq", "hlg"):
        in_opts = []
        if meta.get("color_primaries") in ("unknown", ""):
            in_opts.append("pin=bt2020")
        if meta.get("color_space") in ("unknown", ""):
            in_opts.append("min=bt2020nc")
        if meta.get("color_transfer") in ("unknown", ""):
            in_opts.append("tin=smpte2084" if kind == "pq" else "tin=arib-std-b67")
        in_prefix = (":".join(in_opts) + ":") if in_opts else ""
        return (
            f"zscale={in_prefix}t=linear:npl=100,format=gbrpf32le,"
            "zscale=p=bt709,tonemap=tonemap=hable:desat=0,"
            "zscale=t=bt709:m=bt709:r=tv,format=yuv420p"
        )
    if kind == "bt2020":
        in_opts = []
        if meta.get("color_primaries") in ("unknown", ""):
            in_opts.append("pin=bt2020")
        if meta.get("color_space") in ("unknown", ""):
            in_opts.append("min=bt2020nc")
        if meta.get("color_transfer") in ("unknown", ""):
            in_opts.append("tin=bt709")
        in_prefix = (":".join(in_opts) + ":") if in_opts else ""
        return f"zscale={in_prefix}p=bt709:t=bt709:m=bt709:r=tv,format=yuv420p"
    return ""


def build_atempo(speed):
    if abs(speed - 1.0) < 1e-6:
        return ""
    parts, sp = [], float(speed)
    while sp > 2.0:
        parts.append("atempo=2.0")
        sp /= 2.0
    while sp < 0.5:
        parts.append("atempo=0.5")
        sp /= 0.5
    parts.append(f"atempo={sp:.6f}")
    return "," + ",".join(parts)


def probe_output_counts(path):
    r = subprocess.run(
        ["ffprobe", "-v", "error", "-count_packets",
         "-show_entries", "stream=codec_type,nb_read_packets,nb_frames,duration",
         "-of", "json", path],
        capture_output=True, text=True, check=True,
    )
    streams = json.loads(r.stdout).get("streams", [])
    v_frames, v_dur, a_dur = None, None, None
    for s in streams:
        ct = s.get("codec_type")
        dur = float(s["duration"]) if s.get("duration") not in (None, "N/A") else None
        if ct == "video":
            nf = s.get("nb_frames") or s.get("nb_read_packets")
            v_frames = int(nf) if nf not in (None, "N/A") else None
            v_dur = dur
        elif ct == "audio":
            a_dur = dur
    return v_frames, v_dur, a_dur


def assert_frame_count(planned_frames, actual_frames, out_path):
    if actual_frames is None:
        raise RuntimeError(f"Could not read output frame count from {out_path}")
    if actual_frames != planned_frames:
        raise RuntimeError(
            f"Frame count mismatch for {out_path}: planned {planned_frames} frames, got {actual_frames}"
        )


def parse_loudnorm_json(stderr_text):
    for m in re.finditer(r"\{[^{}]*\"input_i\"[^{}]*\}", stderr_text, re.DOTALL):
        try:
            return json.loads(m.group(0))
        except json.JSONDecodeError:
            continue
    raise RuntimeError(f"Failed to parse loudnorm pass-1 JSON from ffmpeg output:\n{stderr_text[-800:]}")


def check_audio_peaks(out_path, target_tp):
    r = subprocess.run(
        ["ffmpeg", "-hide_banner", "-nostats", "-v", "info", "-i", out_path,
         "-vn", "-af", "astats=metadata=0:reset=0,ebur128=peak=true", "-f", "null", "-"],
        capture_output=True, text=True, check=True,
    )
    err = r.stderr
    channels = {}
    cur_ch = None
    for line in err.splitlines():
        m_ch = re.search(r"Channel:\s*(\d+)", line)
        if m_ch:
            cur_ch = int(m_ch.group(1))
            continue
        if "Overall" in line and "astats" in line:
            cur_ch = None
            continue
        if cur_ch is not None:
            m_pk = re.search(r"Peak level dB:\s*([-\d.inf]+)", line)
            if m_pk:
                val = m_pk.group(1)
                channels[cur_ch] = float("-inf") if val == "-inf" else float(val)

    m_i = re.findall(r"\bI:\s*([-\d.]+)\s*LUFS", err)
    m_tp = re.findall(r"\bPeak:\s*([-\d.]+)\s*dBFS", err)
    meas_i = float(m_i[-1]) if m_i else None
    meas_tp = float(m_tp[-1]) if m_tp else None

    ch_str = ", ".join(f"ch{k}={v:.2f}dB" for k, v in sorted(channels.items())) or "none"
    print(f"[render_edl] Audio check: I={meas_i} LUFS, true_peak={meas_tp} dBTP, channel_peaks=[{ch_str}]")

    finite_peaks = [v for v in channels.values() if math.isfinite(v)]
    clipped = [k for k, v in sorted(channels.items()) if math.isfinite(v) and v >= -0.05]
    if clipped:
        raise RuntimeError(f"Clipped audio detected on channel(s) {clipped}: {ch_str}")
    if finite_peaks and meas_tp is not None and meas_tp > max(target_tp + 0.5, -0.1):
        raise RuntimeError(
            f"True peak {meas_tp:.2f} dBTP exceeds limit ({max(target_tp + 0.5, -0.1):.2f} dBTP)"
        )
    return meas_i, meas_tp, channels


def _write_filter_script(script_dir, text):
    fd, path = tempfile.mkstemp(prefix="edl_fc_", suffix=".txt", dir=script_dir)
    with os.fdopen(fd, "w", encoding="utf-8") as f:
        f.write(text)
    return path


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("edl")
    ap.add_argument("--preview", action="store_true")
    ap.add_argument("--nvenc", action="store_true")
    ap.add_argument("--hdr", choices=["tonemap", "stop"], default=None,
                    help="Action when HDR10/HLG/bt2020 source is detected (default: tonemap)")
    a = ap.parse_args()

    base = os.path.dirname(os.path.abspath(a.edl))
    with open(a.edl, encoding="utf-8") as f:
        E = json.load(f)
    src = os.path.join(base, E["source"])
    meta = probe_video(src)
    sw, sh = meta["width"], meta["height"]
    hdr_mode = a.hdr if a.hdr is not None else E.get("hdr", "tonemap")

    is_hdr, hdr_kind, hdr_summary = detect_hdr(meta)
    if is_hdr:
        if hdr_mode == "stop":
            print(f"[render_edl] ERROR: HDR source detected ({hdr_kind}: {hdr_summary}); "
                  "re-run with --hdr tonemap or convert source to BT.709 first.", file=sys.stderr)
            sys.exit(2)
        hdr_filter = build_hdr_filter(hdr_kind, meta)
        action_desc = "tonemapping to BT.709 via zscale+tonemap=hable" if hdr_kind in ("pq", "hlg") else "converting BT.2020 to BT.709 via zscale"
        print(f"[render_edl] HDR detected ({hdr_kind}: {hdr_summary}): {action_desc}")
    else:
        hdr_filter = ""
        print(f"[render_edl] Color: SDR ({hdr_summary}) -> BT.709")

    W, H = E.get("size", [1080, 1920])
    fps = int(E.get("fps", 30))
    if a.preview:
        W, H = W // 2, H // 2
    au = E.get("audio", {})
    fade = float(au.get("fade", 0.03))
    target_i = float(au.get("lufs", -14.0))
    target_tp = float(au.get("tp", -1.0))
    target_lra = float(au.get("lra", 9.0))
    sr = 48000

    vparts, aparts, vlabels, alabels, avlabels = [], [], [], [], []
    planned_frames = 0
    for k, s in enumerate(E["segments"]):
        f0 = int(s["start_frame"]) if "start_frame" in s else round(float(s["in"]) * fps)
        f1 = int(s["end_frame"]) if "end_frame" in s else round(float(s["out"]) * fps)
        if f1 <= f0:
            raise ValueError(f"Segment {k} has non-positive frame range [{f0}, {f1})")
        sp = float(s.get("speed", 1.0))
        seg_frames = (f1 - f0) if abs(sp - 1.0) < 1e-6 else max(1, round((f1 - f0) / sp))
        seg_dur = seg_frames / fps
        planned_frames += seg_frames

        zoom = float(s.get("zoom", 1.0))
        fx, fy = s.get("focus", [0.5, 0.45])
        drift = float(s.get("drift", 0.0))
        aspect = W / H
        cw = min(sw, sh * aspect)
        ch = cw / aspect
        cw_z, ch_z = cw / zoom, ch / zoom
        x = min(max(fx * sw - cw_z / 2, 0), sw - cw_z)
        y = min(max(fy * sh - ch_z / 2, 0), sh - ch_z)

        v = f"[0:v]fps={fps},trim=start_frame={f0}:end_frame={f1},setpts=PTS-STARTPTS"
        if abs(sp - 1.0) >= 1e-6:
            v += f",setpts=PTS/{sp:.6f},fps={fps},trim=start_frame=0:end_frame={seg_frames},setpts=PTS-STARTPTS"
        if hdr_filter:
            v += f",{hdr_filter}"
        v += f",crop={cw_z:.2f}:{ch_z:.2f}:{x:.2f}:{y:.2f},"
        if drift:
            v += (f"scale=w='{W}*(1+{drift}*t/{seg_dur:.6f})':h='{H}*(1+{drift}*t/{seg_dur:.6f})':eval=frame,"
                  f"crop={W}:{H},")
        else:
            v += f"scale={W}:{H}:flags=lanczos,"
        v += f"setsar=1,format=yuv420p[v{k}]"

        a0 = round(f0 * sr / fps)
        a1 = round(f1 * sr / fps)
        fade_d = min(fade, seg_dur / 2.0)
        atempo = build_atempo(sp)
        aa = (f"[0:a]aresample={sr},atrim=start_sample={a0}:end_sample={a1},asetpts=PTS-STARTPTS{atempo},"
              f"afade=t=in:d={fade_d:.4f},afade=t=out:st={max(0.0, seg_dur - fade_d):.4f}:d={fade_d:.4f}[a{k}]")

        vparts.append(v)
        aparts.append(aa)
        vlabels.append(f"[v{k}]")
        alabels.append(f"[a{k}]")
        avlabels.append(f"[v{k}][a{k}]")

    n = len(E["segments"])
    out = os.path.join(base, E.get("out", "out.mp4"))
    if a.preview:
        out = out.replace(".mp4", ".preview.mp4")
    out_dir = os.path.dirname(os.path.abspath(out))
    os.makedirs(out_dir, exist_ok=True)
    studio_tmp = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), ".tmp")
    script_dir = studio_tmp if os.path.isdir(studio_tmp) else out_dir

    p1_script = p2_script = None
    try:
        # Pass 1: measure concatenated audio for two-pass loudnorm
        fc1 = ";".join(aparts) + ";" + "".join(alabels) + (
            f"concat=n={n}:v=0:a=1[ac];"
            f"[ac]loudnorm=I={target_i}:TP={target_tp}:LRA={target_lra}:print_format=json[anull]"
        )
        p1_script = _write_filter_script(script_dir, fc1)
        p1 = subprocess.run(
            ["ffmpeg", "-hide_banner", "-nostats", "-v", "info", "-i", src,
             "-filter_complex_script", p1_script, "-map", "[anull]", "-f", "null", "-"],
            capture_output=True, text=True, check=True,
        )
        stats = parse_loudnorm_json(p1.stderr)
        if stats.get("input_i") == "-inf":
            print("[render_edl] Warning: audio stream is silent (-inf LUFS); skipping loudnorm.")
            a_tail = f"[ac]aresample={sr}[aout]"
        else:
            limit_lin = 10 ** ((target_tp - 0.1) / 20.0)
            a_tail = (
                f"[ac]loudnorm=I={target_i}:TP={target_tp}:LRA={target_lra}"
                f":measured_I={stats['input_i']}:measured_TP={stats['input_tp']}"
                f":measured_LRA={stats['input_lra']}:measured_thresh={stats['input_thresh']}"
                f":offset={stats['target_offset']}:linear=true:print_format=summary,"
                f"alimiter=limit={limit_lin:.6f}:level=disabled:attack=1:release=50,"
                f"aresample={sr}[aout]"
            )

        # Pass 2: render full CFR video + linear two-pass loudnorm + limiter
        fc2 = ";".join(vparts + aparts) + ";" + "".join(avlabels) + f"concat=n={n}:v=1:a=1[vc][ac];" + a_tail
        p2_script = _write_filter_script(script_dir, fc2)
        vc = (["-c:v", "h264_nvenc", "-preset", "p5", "-cq", "20"] if a.nvenc
              else ["-c:v", "libx264", "-crf", "18" if not a.preview else "26", "-preset", "medium"])
        cmd = [
            "ffmpeg", "-v", "error", "-y", "-i", src,
            "-filter_complex_script", p2_script, "-map", "[vc]", "-map", "[aout]",
            *vc, "-fps_mode", "cfr", "-r", str(fps), "-pix_fmt", "yuv420p",
            "-colorspace", "bt709", "-color_primaries", "bt709", "-color_trc", "bt709",
            "-c:a", "aac", "-b:a", "256k", "-ar", str(sr), "-movflags", "+faststart", out,
        ]
        subprocess.run(cmd, check=True)
    finally:
        for p in (p1_script, p2_script):
            if p and os.path.exists(p):
                os.remove(p)

    actual_frames, v_dur, a_dur = probe_output_counts(out)
    assert_frame_count(planned_frames, actual_frames, out)
    av_delta = abs(v_dur - a_dur) if (v_dur is not None and a_dur is not None) else None
    delta_str = f"{av_delta:.4f}s" if av_delta is not None else "n/a"
    print(f"[render_edl] Frames: {actual_frames}/{planned_frames} OK, A/V delta={delta_str}")
    check_audio_peaks(out, target_tp)
    print("rendered", out)


if __name__ == "__main__":
    main()
