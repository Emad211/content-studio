"""
Background replacement for a talking-head video using Robust Video Matting (RVM).

Pipeline: ffmpeg decode (rgb24 pipe) -> RVM TorchScript (recurrent, temporal) ->
optional alpha choke/feather + EMA temporal smoothing -> composite over a
background (gradient or still image) -> ffmpeg encode (H.264) with original audio.

Usage:
  python bg_replace_rvm.py IN.mp4 OUT.mp4 --model D:\\...\\rvm_mobilenetv3_fp32.torchscript
      [--bg BG.png] [--choke 1] [--feather 1] [--smooth 0.0] [--max-seconds 10]
      [--downsample 1.0] [--device cuda]

Weights: rvm_mobilenetv3_fp32.torchscript from
  https://github.com/PeterL1n/RobustVideoMatting/releases/download/v1.0.0/
RVM code and weights are GPL-3.0 (check licence before commercial use).
Needs: torch (CUDA build for GPU), numpy, ffmpeg/ffprobe on PATH. No extra pip deps.
"""
import argparse
import json
import subprocess
import sys
import time

import numpy as np
import torch
import torch.nn.functional as F
import os
TOOLBOX = os.environ.get("STUDIO_TOOLBOX") or os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), ".toolbox")


def probe(path):
    out = subprocess.check_output([
        "ffprobe", "-v", "error", "-select_streams", "v:0",
        "-show_entries", "stream=width,height,r_frame_rate",
        "-of", "json", path])
    s = json.loads(out)["streams"][0]
    num, den = s["r_frame_rate"].split("/")
    return int(s["width"]), int(s["height"]), float(num) / float(den)


def read_still(path, w, h):
    raw = subprocess.check_output([
        "ffmpeg", "-v", "error", "-i", path, "-vf", f"scale={w}:{h}",
        "-frames:v", "1", "-f", "rawvideo", "-pix_fmt", "rgb24", "-"])
    return np.frombuffer(raw, np.uint8).reshape(h, w, 3)


def gradient_bg(w, h):
    # Simple vertical teal -> deep navy gradient (replace with a video/motion plate later).
    top = np.array([40, 170, 170], np.float32)
    bot = np.array([10, 20, 60], np.float32)
    t = np.linspace(0, 1, h, dtype=np.float32)[:, None, None]
    img = top * (1 - t) + bot * t
    return np.repeat(img, w, axis=1).clip(0, 255).astype(np.uint8)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("inp")
    ap.add_argument("out")
    ap.add_argument("--model", default=os.path.join(TOOLBOX, "models", "rvm_mobilenetv3_fp32.torchscript"))
    ap.add_argument("--bg", default=None, help="still image used as background")
    ap.add_argument("--bg-video", default=None, help="video/motion-graphic background (looped, scaled to fit)")
    ap.add_argument("--lightwrap", type=float, default=0.0, help="0-1: bleed background colour into the subject edge (natural look, 0.3 typical)")
    ap.add_argument("--wrap-size", type=int, default=15, help="light-wrap radius in px at 1080p")
    ap.add_argument("--nvenc", action="store_true", help="encode with h264_nvenc")
    ap.add_argument("--choke", type=int, default=0, help="erode alpha by N px (min filter)")
    ap.add_argument("--feather", type=int, default=0, help="soften alpha by N px (box blur)")
    ap.add_argument("--smooth", type=float, default=0.0, help="EMA on alpha, 0=off (0.5 typical)")
    ap.add_argument("--max-seconds", type=float, default=0)
    ap.add_argument("--downsample", type=float, default=1.0)
    ap.add_argument("--device", default="cuda" if torch.cuda.is_available() else "cpu")
    a = ap.parse_args()

    w, h, fps = probe(a.inp)
    dev = torch.device(a.device)
    model = torch.jit.load(a.model, map_location=dev).eval()

    bg = read_still(a.bg, w, h) if a.bg else gradient_bg(w, h)
    bg_t = torch.from_numpy(bg).to(dev).permute(2, 0, 1).float().div(255)  # 3,H,W

    dec_cmd = ["ffmpeg", "-v", "error", "-i", a.inp]
    if a.max_seconds:
        dec_cmd += ["-t", str(a.max_seconds)]
    dec_cmd += ["-an", "-f", "rawvideo", "-pix_fmt", "rgb24", "-"]
    enc_cmd = ["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24",
               "-s", f"{w}x{h}", "-r", f"{fps}", "-i", "-"]
    if a.max_seconds:
        enc_cmd += ["-t", str(a.max_seconds)]
    enc_cmd += ["-i", a.inp, "-map", "0:v", "-map", "1:a?", "-c:v", "h264_nvenc" if a.nvenc else "libx264",
                *(["-preset", "p5", "-cq", "18"] if a.nvenc else ["-preset", "medium", "-crf", "18"]), "-pix_fmt", "yuv420p",
                "-c:a", "aac", "-shortest", a.out]
    bgd = None
    if a.bg_video:
        bgd = subprocess.Popen(["ffmpeg", "-v", "error", "-stream_loop", "-1", "-i", a.bg_video, "-an", "-vf",
                                f"scale={w}:{h}:force_original_aspect_ratio=increase,crop={w}:{h},fps={fps}",
                                "-f", "rawvideo", "-pix_fmt", "rgb24", "-"], stdout=subprocess.PIPE)
    dec = subprocess.Popen(dec_cmd, stdout=subprocess.PIPE)
    enc = subprocess.Popen(enc_cmd, stdin=subprocess.PIPE)

    fsize = w * h * 3
    rec = [None] * 4
    prev_alpha = None
    n = 0
    if dev.type == "cuda":
        torch.cuda.reset_peak_memory_stats(dev)
    t0 = time.time()
    with torch.inference_mode():
        while True:
            buf = dec.stdout.read(fsize)
            if len(buf) < fsize:
                break
            src = torch.frombuffer(bytearray(buf), dtype=torch.uint8).to(dev)
            src = src.view(h, w, 3).permute(2, 0, 1).float().div(255)[None]  # 1,3,H,W (single frame)
            fgr, pha, *rec = model(src, *rec, a.downsample)
            alpha = pha[0]  # 1,H,W
            fg = fgr[0]     # 3,H,W

            if a.choke > 0:
                k = 2 * a.choke + 1
                alpha = -F.max_pool2d(-alpha[None], k, 1, a.choke)[0]
            if a.feather > 0:
                k = 2 * a.feather + 1
                alpha = F.avg_pool2d(alpha[None], k, 1, a.feather)[0]
            if a.smooth > 0 and prev_alpha is not None:
                alpha = a.smooth * prev_alpha + (1 - a.smooth) * alpha
            prev_alpha = alpha

            if bgd is not None:
                bb = bgd.stdout.read(fsize)
                if len(bb) == fsize:
                    bg_t = torch.frombuffer(bytearray(bb), dtype=torch.uint8).to(dev).view(h, w, 3).permute(2, 0, 1).float().div(255)
            if a.lightwrap > 0:
                r = max(3, int(a.wrap_size * h / 1080)) | 1
                bgb = F.avg_pool2d(bg_t[None], r * 2 + 1, 1, r)[0]            # blurred background colour
                inner = F.avg_pool2d(alpha[None], r * 2 + 1, 1, r)[0]         # alpha blurred inward
                wmask = (alpha * (1 - inner)).clamp(0, 1) * 2.0               # strongest at the subject edge
                fg = fg * (1 - a.lightwrap * wmask) + bgb * (a.lightwrap * wmask)
            comp = fg * alpha + bg_t * (1 - alpha)  # 3,H,W
            out = (comp.clamp(0, 1) * 255).byte().permute(1, 2, 0).contiguous()
            enc.stdin.write(out.cpu().numpy().tobytes())
            n += 1
    if dev.type == "cuda":
        torch.cuda.synchronize(dev)
    dt = time.time() - t0
    dec.stdout.close()
    enc.stdin.close()
    enc.wait()
    dec.wait()
    if bgd is not None:
        bgd.kill()

    vram = torch.cuda.max_memory_allocated(dev) / 2**30 if dev.type == "cuda" else 0.0
    print(f"frames={n} size={w}x{h} fps={fps:.2f} device={dev} "
          f"time={dt:.2f}s  sec_per_frame={dt / max(n, 1):.4f}  "
          f"realtime_x={(n / fps) / dt:.2f}  peak_vram_gb={vram:.2f}")


if __name__ == "__main__":
    sys.exit(main())
