"""Speaker "stage": matte the person (RVM, GPU), grade + relight them, put them in a designed backdrop, and
move a virtual camera (push-ins, roll, pan, parallax between person and backdrop) - one pass, one opaque video.

Usage (venv-gpu):
  python tools/compose_stage.py CUT.mp4 STAGE.mp4 [--edl edl.json] [--moves moves.json] [--size 1080x960]
        [--center-y 720] [--theme ink|file.json] [--rim 0.7] [--max-seconds 0] [--downsample 0.75]
CUT.mp4   vertical footage already cut (tools/render_edl.py). --edl lets the matte memory reset at every hard cut.
moves.json: {"keys":[{"t":0,"fg":{"s":1,"rot":0,"x":0,"y":0},"bg":{"s":1,"rot":0,"x":0,"y":0}}, ...]}
  smooth-step between keys. fg: s=zoom, rot=degrees (roll), x/y = pan in SOURCE px. bg: same but x/y in backdrop px.
  Different fg/bg motion = parallax = a fake camera orbit around the speaker.
Theme json keys: bg_top, bg_bottom, accent, grid, beam (hex strings). Weights: $STUDIO_TOOLBOX\\models.
"""
import argparse, json, math, subprocess, sys, time
import numpy as np
import torch
import torch.nn.functional as F
import os
TOOLBOX = os.environ.get("STUDIO_TOOLBOX") or os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), ".toolbox")

MODEL = os.path.join(TOOLBOX, "models", "rvm_mobilenetv3_fp32.torchscript")
THEMES = {"ink": {"bg_top": "#0b0e14", "bg_bottom": "#161c28", "accent": "#ff5a14", "grid": "#1f2736", "beam": "#2a3550"}}

def hexrgb(h):
    h = h.lstrip("#"); return [int(h[i:i + 2], 16) / 255 for i in (0, 2, 4)]

def smooth(x): return x * x * (3 - 2 * x)

def cam_at(keys, t, who):
    if not keys: return dict(s=1.0, rot=0.0, x=0.0, y=0.0)
    if t <= keys[0]["t"]: return keys[0][who]
    for a, b in zip(keys, keys[1:]):
        if a["t"] <= t <= b["t"]:
            k = smooth((t - a["t"]) / max(1e-6, b["t"] - a["t"]))
            return {n: a[who][n] + (b[who][n] - a[who][n]) * k for n in ("s", "rot", "x", "y")}
    return keys[-1][who]

def probe(path):
    o = json.loads(subprocess.check_output(["ffprobe", "-v", "error", "-select_streams", "v:0", "-show_entries",
                                            "stream=width,height,r_frame_rate", "-of", "json", path]))["streams"][0]
    n, d = o["r_frame_rate"].split("/"); return int(o["width"]), int(o["height"]), float(n) / float(d)

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("inp"); ap.add_argument("out"); ap.add_argument("--edl"); ap.add_argument("--moves")
    ap.add_argument("--size", default="1080x960"); ap.add_argument("--center-y", type=float, default=720)
    ap.add_argument("--theme", default="ink"); ap.add_argument("--rim", type=float, default=0.7)
    ap.add_argument("--max-seconds", type=float, default=0); ap.add_argument("--downsample", type=float, default=0.75)
    ap.add_argument("--model", default=MODEL); ap.add_argument("--fade-from", type=float, default=850); ap.add_argument("--fade-len", type=float, default=70); ap.add_argument("--sat", type=float, default=1.0); ap.add_argument("--exposure", type=float, default=1.12)
    a = ap.parse_args()
    SW, SH = map(int, a.size.split("x"))
    sw, sh, fps = probe(a.inp)
    dev = torch.device("cuda" if torch.cuda.is_available() else "cpu")
    model = torch.jit.load(a.model, map_location=dev).eval()
    th = THEMES.get(a.theme) or json.load(open(a.theme)); top, bot, acc, grid, beam = (torch.tensor(hexrgb(th[k]), device=dev).view(3, 1, 1) for k in ("bg_top", "bg_bottom", "accent", "grid", "beam"))
    keys = json.load(open(a.moves))["keys"] if a.moves else []
    cuts = set()
    if a.edl:
        t = 0.0
        for s in json.load(open(a.edl))["segments"][:-1]:
            t += (s["out"] - s["in"]) / s.get("speed", 1.0); cuts.add(round(t * fps))

    # stage pixel grid in window-normalised units (-1..1)
    ys, xs = torch.meshgrid(torch.linspace(-1, 1, SH, device=dev), torch.linspace(-1, 1, SW, device=dev), indexing="ij")
    base_hw, base_hh = sw / 2, (sw / 2) * SH / SW   # source window at zoom 1: full width, aspect of stage
    cy0 = a.center_y

    def window_grid(c):
        s, r = c["s"], math.radians(c["rot"]); hw, hh = base_hw / s, base_hh / s
        px, py = xs * hw, ys * hh
        X = math.cos(r) * px - math.sin(r) * py + sw / 2 + c["x"]; Y = math.sin(r) * px + math.cos(r) * py + cy0 + c["y"]
        return torch.stack([X / (sw / 2) - 1, Y / (sh / 2) - 1], -1)[None]

    def backdrop(c, t):
        s, r = c["s"], math.radians(c["rot"])
        px, py = xs * (SW / 2) / s, ys * (SH / 2) / s
        X = math.cos(r) * px - math.sin(r) * py + c["x"] + 14 * t; Y = math.sin(r) * px + math.cos(r) * py + c["y"]
        v = ((ys + 1) / 2)[None]
        img = top * (1 - v) + bot * v                                           # 3,H,W vertical gradient
        d = ((X + Y) / 1.4)                                                     # diagonal soft beam
        img = img + beam * (0.55 * torch.exp(-((d - SW * 0.15) / (SW * 0.30)) ** 2))[None]
        gx = torch.abs(((X % 96) + 96) % 96 - 48) ; gy = torch.abs(((Y % 96) + 96) % 96 - 48)
        line = ((48 - gx) < 1.2).float() + ((48 - gy) < 1.2).float()
        img = img + grid * (0.5 * line.clamp(0, 1))[None]
        return img

    enc = ["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{SW}x{SH}", "-r", f"{fps}", "-i", "-"]
    if a.max_seconds: enc += ["-t", str(a.max_seconds)]
    enc += ["-i", a.inp, "-map", "0:v", "-map", "1:a?", "-c:v", "h264_nvenc", "-preset", "p5", "-cq", "17", "-pix_fmt", "yuv420p",
            "-c:a", "aac", "-b:a", "256k", "-shortest", a.out]
    dec = ["ffmpeg", "-v", "error", "-i", a.inp] + (["-t", str(a.max_seconds)] if a.max_seconds else []) + ["-an", "-f", "rawvideo", "-pix_fmt", "rgb24", "-"]
    pd = subprocess.Popen(dec, stdout=subprocess.PIPE); pe = subprocess.Popen(enc, stdin=subprocess.PIPE)
    fsize = sw * sh * 3; rec = [None] * 4; n = 0; t0 = time.time()
    gen = torch.Generator(device=dev)
    rows = torch.arange(sh, device=dev).float()
    fade = (1 - torch.clamp((rows - a.fade_from) / a.fade_len, 0, 1) ** 2 * (3 - 2 * torch.clamp((rows - a.fade_from) / a.fade_len, 0, 1))).view(1, sh, 1)
    wb = torch.tensor([0.945, 1.0, 1.07], device=dev).view(3, 1, 1)
    with torch.inference_mode():
        while True:
            buf = pd.stdout.read(fsize)
            if len(buf) < fsize: break
            if n in cuts: rec = [None] * 4
            t = n / fps
            src = torch.frombuffer(bytearray(buf), dtype=torch.uint8).to(dev).view(sh, sw, 3).permute(2, 0, 1).float().div(255)[None]
            fgr, pha, *rec = model(src, *rec, a.downsample)
            fg, al = fgr[0], pha[0]
            al = -F.max_pool2d(-al[None], 3, 1, 1)[0]; al = F.avg_pool2d(al[None], 3, 1, 1)[0]     # choke 1, feather 1
            al_raw = al
            al = al * fade                                                                       # body fades into the dark below the hands (hides the desk/laptop)
            cf, cb = cam_at(keys, t, "fg"), cam_at(keys, t, "bg")
            g = window_grid(cf)
            fg_s = F.grid_sample(torch.cat([src[0], al, al_raw], 0)[None], g, mode="bilinear", padding_mode="border", align_corners=False)[0]
            col, alpha, alpha_raw = fg_s[:3], fg_s[3:4], fg_s[4:5]
            # grade: white balance, exposure, contrast, saturation, split tone
            col = (col * wb * a.exposure).clamp(0, 1)
            col = ((col - 0.5) * 1.12 + 0.5).clamp(0, 1)
            lum = (0.299 * col[0] + 0.587 * col[1] + 0.114 * col[2])[None]
            col = (lum + (col - lum) * a.sat)
            col = col + torch.tensor([-0.012, 0.0, 0.022], device=dev).view(3, 1, 1) * (1 - lum) + torch.tensor([0.02, 0.006, -0.012], device=dev).view(3, 1, 1) * lum
            # rim light from the right (accent) at the subject edge
            rim = (alpha - torch.roll(alpha, -6, 2)).clamp(0, 1); rim = F.avg_pool2d(rim[None], 5, 1, 2)[0] * 2.2
            col = col + acc * (a.rim * rim.clamp(0, 1))
            bg = backdrop(cb, t)
            ao = F.avg_pool2d(alpha_raw[None], 81, 1, 40)[0]                                       # ambient occlusion around the subject
            bg = bg * (1 - 0.35 * ao)
            comp = col.clamp(0, 1) * alpha + bg * (1 - alpha)
            comp = comp * (1 - 0.65 * torch.clamp((ys[..., None].permute(2, 0, 1) - 0.62) / 0.38, 0, 1))   # bottom edge falls into the dark
            vig = 1 - 0.28 * (xs ** 2 + ys ** 2).clamp(0, 1.4)[None]
            gen.manual_seed(n); grain = (torch.rand(1, SH, SW, device=dev, generator=gen) - 0.5) * 0.025
            comp = (comp * vig + grain).clamp(0, 1)
            pe.stdin.write((comp * 255).byte().permute(1, 2, 0).contiguous().cpu().numpy().tobytes())
            n += 1
    pe.stdin.close(); pe.wait(); pd.wait()
    dt = time.time() - t0
    print(f"frames={n} {SW}x{SH} time={dt:.1f}s realtime_x={(n / fps) / dt:.2f}")

if __name__ == "__main__":
    sys.exit(main())
