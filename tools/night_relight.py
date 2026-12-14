"""Day-for-night relight of a talking-head shot: person matte (RVM) -> separate grade for room and person.

Usage (venv-gpu):
  python tools/night_relight.py IN.mp4 OUT.mp4 --preset front|right|tungsten [--set key=value ...] [--stills 0.5,1.5]
--stills writes OUT_<t>.png frames instead of a video (fast look-dev). Values are linear-light numbers.
Look (all tweakable with --set):
  room:   bg_gain (exposure of the wall), bg_tint (rgb), bg_blur (px @1080w), spill_* (monitor glow on the wall),
          lamp_* (small warm practical), vignette
  person: fg_gain, key (front = screen in front of the face / right = screen at frame right), key_tint, key_falloff,
          fill (shadow-side level), skin_keep (0..1 how much original warmth survives the cool key), rim
  finish: contrast, shadow_tint, sat, grain
RVM weights are GPL-3.0 (fine for our own content).
"""
import argparse, json, os, subprocess
import numpy as np, torch, torch.nn.functional as F, cv2
TOOLBOX = os.environ.get("STUDIO_TOOLBOX") or os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), ".toolbox")

PRESETS = {
    "front": dict(bg_gain=0.16, bg_tint=[0.78, 0.90, 1.18], bg_blur=6, spill_xy=[0.5, 0.62], spill_r=0.55,
                  spill_rgb=[0.20, 0.36, 0.70], spill_gain=0.22, lamp_xy=[0.08, 0.30], lamp_r=0.35,
                  lamp_rgb=[1.0, 0.55, 0.25], lamp_gain=0.10, vignette=0.55,
                  fg_gain=0.62, key="front", key_tint=[0.86, 0.95, 1.12], key_falloff=0.85, fill=0.30,
                  skin_keep=0.55, rim=0.0, flatten=0.35, screen=0, screen_gain=0.92, contrast=1.12, shadow_tint=[0.010, 0.016, 0.030], sat=0.88, grain=0.010),
    "right": dict(bg_gain=0.15, bg_tint=[0.78, 0.90, 1.18], bg_blur=6, spill_xy=[0.92, 0.62], spill_r=0.60,
                  spill_rgb=[0.20, 0.38, 0.78], spill_gain=0.30, lamp_xy=[0.06, 0.25], lamp_r=0.30,
                  lamp_rgb=[1.0, 0.55, 0.25], lamp_gain=0.08, vignette=0.55,
                  fg_gain=0.62, key="right", key_tint=[0.82, 0.94, 1.18], key_falloff=0.9, fill=0.22,
                  skin_keep=0.5, rim=0.0, flatten=0.6, screen=1, screen_gain=0.92, contrast=1.12, shadow_tint=[0.010, 0.016, 0.030], sat=0.88, grain=0.010),
    "tungsten": dict(bg_gain=0.10, bg_tint=[1.04, 0.98, 0.89], bg_lift=0.0048, bg_blur=1.4,
                     spill_xy=[0.42, 0.30], spill_r=0.42, spill_rgb=[1.0, 0.68, 0.38], spill_gain=0.16,
                     lamp_xy=[0.02, 0.56], lamp_r=0.66, lamp_rgb=[1.0, 0.70, 0.38], lamp_mul=0.30, lamp_gain=0.002, vignette=0.52,
                     fg_gain=1.06, key="left", key_tint=[1.42, 1.00, 0.52], fill_tint=[0.88, 0.96, 1.06],
                     key_falloff=0.85, fill=0.15, skin_keep=0.30, rim=0.0, flatten=0.22, screen=0, screen_gain=0.92,
                     contrast=1.12, shadow_tint=[0.016, 0.018, 0.023], sat=0.84, grain=0.0),
}
RVM = os.path.join(TOOLBOX, "models", "rvm_mobilenetv3_fp32.torchscript")
YUNET = os.path.join(TOOLBOX, "models", "face_detection_yunet_2023mar.onnx")


def lin(x): return x.clamp(0, 1) ** 2.2
def srgb(x): return x.clamp(0, 1) ** (1 / 2.2)


def radial(h, w, cx, cy, r, dev):
    yy, xx = torch.meshgrid(torch.linspace(0, 1, h, device=dev), torch.linspace(0, 1, w, device=dev), indexing="ij")
    d = ((xx - cx) ** 2 + ((yy - cy) * h / w) ** 2).sqrt() / max(r, 1e-3)
    return (1 - d.clamp(0, 1)) ** 2  # smooth falloff


def screen_mask(u8, prev):
    """Monitor masks (full res, EMA-smoothed): H = glowing screen (largest blue region, convex hull),
    M = H + the dark bezel/title bar directly above it (never the bright wall). Returns stacked [H, M]."""
    sm = cv2.resize(u8, (270, int(270 * u8.shape[0] / u8.shape[1]))).astype(np.int16)
    r, g, b = sm[..., 0], sm[..., 1], sm[..., 2]
    m = ((b > r + 25) & (b > 70)).astype(np.uint8)
    m = cv2.morphologyEx(m, cv2.MORPH_CLOSE, np.ones((9, 9), np.uint8))
    n, lab, st, _ = cv2.connectedComponentsWithStats(m)
    H = np.zeros(m.shape, np.float32); M = H.copy()
    if n > 1:
        i = 1 + int(np.argmax(st[1:, cv2.CC_STAT_AREA]))
        if st[i, cv2.CC_STAT_AREA] > 0.01 * m.size:
            hull = cv2.convexHull(np.argwhere(lab == i)[:, ::-1].astype(np.int32))
            cv2.fillConvexPoly(H, hull, 1.0)
            dy = max(2, int(0.12 * st[i, cv2.CC_STAT_HEIGHT]))
            E = H.copy()
            for k in range(1, dy + 1):
                E[:-k] = np.maximum(E[:-k], H[k:])
            lum = 0.3 * r + 0.59 * g + 0.11 * b
            ok = ((lum < 95) | (b > r + 15)).astype(np.float32)
            M = np.maximum(H, E * ok)
            M = cv2.morphologyEx(M, cv2.MORPH_OPEN, np.ones((3, 3), np.uint8))
    out = np.stack([cv2.resize(cv2.GaussianBlur(x, (0, 0), 1.0), (u8.shape[1], u8.shape[0])) for x in (H, M)])
    return out if prev is None else 0.35 * prev + 0.65 * out


def gblur(x, sigma):
    if sigma <= 0: return x
    k = int(sigma * 3) * 2 + 1
    g = torch.exp(-torch.linspace(-(k // 2), k // 2, k, device=x.device) ** 2 / (2 * sigma ** 2)); g = g / g.sum()
    c = x.shape[1]
    x = F.conv2d(F.pad(x, (k // 2, k // 2, 0, 0), mode="replicate"), g.view(1, 1, 1, k).repeat(c, 1, 1, 1), groups=c)
    return F.conv2d(F.pad(x, (0, 0, k // 2, k // 2), mode="replicate"), g.view(1, 1, k, 1).repeat(c, 1, 1, 1), groups=c)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("inp"); ap.add_argument("out"); ap.add_argument("--preset", default="front")
    ap.add_argument("--set", nargs="*", default=[]); ap.add_argument("--stills")
    ap.add_argument("--ss", type=float); ap.add_argument("--t", type=float)
    ap.add_argument("--monitor", help="SAM2 mask video of the whole monitor (tools/sam2_track.py); replaces the colour guess")
    ap.add_argument("--extra-fg", help="mask video (e.g. SAM2 hand) always treated as foreground")
    ap.add_argument("--no-chair", action="store_true", help="disable the dark-object (chair) foreground rule")
    a = ap.parse_args()
    P = dict(PRESETS[a.preset])
    for kv in a.set:
        k, v = kv.split("="); P[k] = json.loads(v)
    dev = torch.device("cuda")
    pr = subprocess.run(["ffprobe", "-v", "error", "-select_streams", "v:0", "-show_entries",
                         "stream=width,height,r_frame_rate:stream_side_data=rotation:stream_tags=rotate",
                         "-of", "json", a.inp], capture_output=True, text=True)
    st = json.loads(pr.stdout)["streams"][0]
    w, h, fps = int(st["width"]), int(st["height"]), st["r_frame_rate"]
    rot = next((sd["rotation"] for sd in st.get("side_data_list", []) if "rotation" in sd),
               st.get("tags", {}).get("rotate", 0))
    if abs(int(float(rot))) % 180 == 90:
        w, h = h, w
    fpsf = eval(fps)
    stills = sorted(float(s) for s in a.stills.split(",")) if a.stills else []
    pre = ["ffmpeg", "-v", "error"] + (["-ss", str(a.ss)] if a.ss else []) + ["-i", a.inp] + \
          (["-t", str(a.t if a.t else (max(stills) + 0.1 if stills else 1e9))] if (a.t or stills) else [])
    dec = subprocess.Popen(pre + ["-an", "-f", "rawvideo", "-pix_fmt", "rgb24", "-"], stdout=subprocess.PIPE)
    mdec = None; xdec = None
    if a.extra_fg:
        xpre = [x if x != a.inp else a.extra_fg for x in pre]
        xdec = subprocess.Popen(xpre + ["-f", "rawvideo", "-pix_fmt", "gray", "-s", f"{w}x{h}", "-"], stdout=subprocess.PIPE)
    if a.monitor:
        mpre = [x if x != a.inp else a.monitor for x in pre]
        mdec = subprocess.Popen(mpre + ["-f", "rawvideo", "-pix_fmt", "gray", "-s", f"{w}x{h}", "-"], stdout=subprocess.PIPE)
    enc = None
    if not stills:
        enc = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{w}x{h}",
                                "-r", fps, "-i", "-", "-c:v", "libx264", "-crf", "14", "-preset", "medium",
                                "-pix_fmt", "yuv420p", a.out], stdin=subprocess.PIPE)
    rvm = torch.jit.load(RVM, map_location=dev).eval()
    det = cv2.FaceDetectorYN.create(YUNET, "", (320, 320), 0.6)
    T = lambda v: torch.tensor(v, device=dev, dtype=torch.float32).view(3, 1, 1)
    # static room light maps
    spill = radial(h, w, *P["spill_xy"], P["spill_r"], dev) * P["spill_gain"]
    lamp = radial(h, w, *P["lamp_xy"], P["lamp_r"], dev) * P["lamp_gain"]
    lamp_mul = radial(h, w, *P["lamp_xy"], P["lamp_r"], dev) * P.get("lamp_mul", 0.0)
    vig = 1 - P["vignette"] * (1 - radial(h, w, 0.5, 0.45, 0.95, dev).sqrt())
    rec, prev_a, face, scr, prev_chair = [None] * 4, None, None, None, None
    n, fsize = 0, w * h * 3
    with torch.inference_mode():
        while True:
            buf = dec.stdout.read(fsize)
            if len(buf) < fsize: break
            u8 = np.frombuffer(buf, np.uint8).reshape(h, w, 3)
            src = torch.from_numpy(u8.copy()).to(dev).permute(2, 0, 1).float().div(255)
            fgr, pha, *rec = rvm(src[None], *rec, 0.25)
            al = ((pha[0] - P.get("choke", 0.08)) / (1 - 2 * P.get("choke", 0.08))).clamp(0, 1)
            al = 0.4 * prev_a + 0.6 * al if prev_a is not None else al; prev_a = al
            # face centre (smoothed) for the key light
            sm = cv2.resize(u8, (320, int(320 * h / w)))
            det.setInputSize((sm.shape[1], sm.shape[0]))
            _, fs = det.detect(sm[:, :, ::-1].copy())
            if fs is not None and len(fs):
                f = max(fs, key=lambda r: r[2] * r[3]); s = w / 320
                cur = np.array([(f[0] + f[2] / 2) * s / w, (f[1] + f[3] / 2) * s / h, f[3] * s / h])
                face = cur if face is None else 0.85 * face + 0.15 * cur
            fx, fy, fh = face if face is not None else (0.5, 0.4, 0.15)
            # ---- dark objects attached to the body below the shoulder line (the chair) are foreground:
            #      they never get wall blur or monitor spill (that was the shoulder halo + flicker)
            if not a.no_chair and face is not None:
                lum = (0.3 * src[0] + 0.59 * src[1] + 0.11 * src[2])
                yy = torch.linspace(0, 1, h, device=dev).view(h, 1).expand(h, w)
                horizon = ((yy - (fy - fh * 0.15)) / (fh * 0.25)).clamp(0, 1)      # 0 above ~eye line -> 1 at the mouth
                kk = int(0.14 * w) | 1
                near = F.max_pool2d(F.max_pool2d((al > 0.5).float()[None], (1, kk), 1, (0, kk // 2)), (kk, 1), 1, (kk // 2, 0))[0, 0]  # within ~14 % width of the body
                chair = ((0.20 - lum) / 0.08).clamp(0, 1) * horizon * near
                chair = gblur(chair[None, None], 3 * w / 1080)[0, 0]
                chair = 0.6 * prev_chair + 0.4 * chair if prev_chair is not None else chair; prev_chair = chair
                al = torch.maximum(al, chair[None])
            if xdec is not None:
                xb = xdec.stdout.read(w * h)
                if len(xb) == w * h:
                    xm = torch.frombuffer(bytearray(xb), dtype=torch.uint8).to(dev).view(1, h, w).float() / 255
                    al = torch.maximum(al, xm)
            t = n / fpsf
            hits = [s for s in stills if abs(s - t) < 0.5 / fpsf] if stills else []
            if mdec is not None:
                mb = mdec.stdout.read(w * h)
                if len(mb) == w * h:
                    Ms = torch.frombuffer(bytearray(mb), dtype=torch.uint8).to(dev).view(h, w).float() / 255
                    Hs = Ms
                    if n == 0 and Ms.sum() > 0:  # monitor glow on the wall starts at the real monitor
                        yy, xx = torch.nonzero(Ms > 0.5, as_tuple=True)
                        spill = radial(h, w, xx.float().mean().item() / w, yy.float().mean().item() / h,
                                       P["spill_r"], dev) * P["spill_gain"]
            elif P.get("screen"):
                scr = screen_mask(u8, scr)
            if stills and not hits:
                n += 1
                continue
            L = lin(src)
            # ---- room: blur only the background (alpha-normalised so the person does not smear into it)
            inv = (1 - al).clamp(0, 1)
            sig = P["bg_blur"] * w / 1080
            wall = inv
            if mdec is not None:
                k = int(14 * w / 1080) | 1
                Mx = F.max_pool2d(Ms[None, None], k, 1, k // 2)[0, 0]
                wall = inv * (1 - Mx)
            elif P.get("screen"):
                Hs, Ms = (torch.from_numpy(x).to(dev) for x in scr)
                k = int(14 * w / 1080) | 1  # margin so the dark bezel never smears into the wall blur
                Mx = F.max_pool2d(Ms[None, None], k, 1, k // 2)[0, 0]
                wall = inv * (1 - Mx)  # the monitor is a sharp object, not blurred wall
            bgb = gblur((L * wall)[None], sig)[0] / gblur(wall[None], sig)[0].clamp(min=1e-3)
            room = bgb * (P["bg_gain"] * T(P["bg_tint"]) + lamp_mul[None] * T(P["lamp_rgb"])) + spill[None] * T(P["spill_rgb"]) + lamp[None] * T(P["lamp_rgb"]) + P.get("bg_lift", 0.0)
            # ---- person: screen key
            if P["key"] == "front":
                km = radial(h, w, fx, fy + fh * 0.15, fh * 3.2 * P["key_falloff"] + 0.15, dev)
            elif P["key"] == "left":
                xx = torch.linspace(0, 1, w, device=dev).view(1, w).expand(h, w)
                side = (((fx + fh * 0.85) - xx) / (fh * 1.45)).clamp(0, 1)  # 1 left edge of head -> 0 right edge
                km = side ** 1.15 * radial(h, w, fx - fh * 0.45, fy + fh * 0.05, fh * 3.8 * P["key_falloff"] + 0.25, dev)
            else:
                xx = torch.linspace(0, 1, w, device=dev).view(1, w).expand(h, w)
                side = ((xx - (fx - fh * 0.9)) / (fh * 1.8)).clamp(0, 1)  # 0 left edge of head -> 1 right edge
                km = side ** 1.3 * radial(h, w, fx + fh * 0.3, fy, fh * 3.5 * P["key_falloff"] + 0.2, dev)
            light = P["fill"] + (1 - P["fill"]) * km
            rp = pha[0].clamp(0, 1)                        # RVM's own confidence: its colours only where it saw a person
            FG = lin(fgr[0]) * rp + L * (1 - rp)           # chair / hand / extra-fg pixels keep the plate colour
            if P.get("flatten", 0) > 0:  # remove the original (daylight) shading direction before relighting
                Y = (0.3 * FG[0] + 0.59 * FG[1] + 0.11 * FG[2])[None] * al
                sg = fh * h * 0.35
                S = gblur(Y[None], sg)[0] / gblur(al[None], sg)[0].clamp(min=1e-3)
                ref = (S * al).sum() / al.sum().clamp(min=1)
                FG = FG * ((ref / S.clamp(min=1e-4)) ** P["flatten"]).clamp(0.5, 2.0)
            cool = T(P["key_tint"]) * (1 - P["skin_keep"]) + P["skin_keep"]
            if P.get("fill_tint") is not None:
                person = FG * P["fg_gain"] * (P["fill"] * T(P["fill_tint"]) + (1 - P["fill"]) * km[None] * cool)
            else:
                person = FG * P["fg_gain"] * light[None] * cool
            if P["rim"] > 0:
                edge = (al - gblur(al[None], 6 * w / 1080)[0]).clamp(0, 1) * 4
                person = person + edge * P["rim"] * T(P["spill_rgb"]) * km.sqrt()[None]
            out = person * al + room * inv
            if mdec is not None or P.get("screen"):
                Hm, Mm = Hs * inv, Ms * inv  # person in front of the monitor stays person
                bezel = (Mm - Hm).clamp(0, 1)
                out = out * (1 - Mm) + L * P["screen_gain"] * Hm + L * 0.45 * T(P["bg_tint"]) * bezel
            out = out * vig[None]
            # ---- finish: contrast around mid grey (in display space), shadow tint, saturation, grain
            d = srgb(out)
            d = ((d - 0.42) * P["contrast"] + 0.42).clamp(0, 1)
            d = d + T(P["shadow_tint"]) * (1 - d) ** 3
            g = d.mean(0, keepdim=True); d = g + (d - g) * P["sat"]
            if P["grain"] > 0:
                gen = torch.Generator(device=dev).manual_seed(1000 + n)
                d = d + torch.randn((1, h, w), generator=gen, device=dev) * P["grain"]
            o = (d.clamp(0, 1) * 255).byte().permute(1, 2, 0).contiguous().cpu().numpy()
            if stills:
                for s in hits:
                    p = os.path.splitext(a.out)[0] + f"_{s:.2f}.png"; cv2.imwrite(p, o[:, :, ::-1]); print(p)
            else:
                enc.stdin.write(o.tobytes())
            n += 1
    dec.stdout.close(); dec.wait()
    if mdec: mdec.stdout.close(); mdec.wait()
    if xdec: xdec.stdout.close(); xdec.wait()
    if enc: enc.stdin.close(); enc.wait(); print(f"{n} frames -> {a.out}")


if __name__ == "__main__":
    main()
