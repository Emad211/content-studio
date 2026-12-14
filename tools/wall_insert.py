"""Put images into the empty picture frames on the wall (tracked, occluded by the person, softness/grain matched).

Usage (venv-gpu):
  python tools/wall_insert.py IN.mp4 OUT.mp4 --img top=poster_top.png --img left=poster_left.png [--ref 0] [--debug ref.png]
Frames are found automatically on frame --ref: interiors of dark borders that are blank (low texture) linen,
'top' = the wider landscape one, 'left' = the taller portrait one. Camera shake is tracked by phase correlation
of the frame-wall block; the person (RVM matte) always stays in front. Insert this BEFORE night_relight.py so the
posters get the same night grade as the wall.
"""
import argparse, subprocess
import numpy as np, cv2, torch
import os
TOOLBOX = os.environ.get("STUDIO_TOOLBOX") or os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), ".toolbox")

RVM = os.path.join(TOOLBOX, "models", "rvm_mobilenetv3_fp32.torchscript")


def find_frames(bgr):
    s = 720 / bgr.shape[1]
    sm = cv2.resize(bgr, (720, int(bgr.shape[0] * s)))
    g = cv2.cvtColor(sm, cv2.COLOR_BGR2GRAY)
    cnts, hier = cv2.findContours((g < 70).astype(np.uint8) * 255, cv2.RETR_CCOMP, cv2.CHAIN_APPROX_SIMPLE)
    cands = []
    for i, cn in enumerate(cnts):
        if hier[0][i][3] < 0: continue
        x, y, w, h = cv2.boundingRect(cn)
        if w * h < 3000 or w * h > 60000: continue
        inner = g[y + 3:y + h - 3, x + 3:x + w - 3]
        if inner.size == 0 or inner.std() > 16 or inner.mean() < 90: continue  # blank, light linen only
        cands.append((x / s, y / s, w / s, h / s))
    out = {}
    land = [c for c in cands if c[2] > c[3]]; port = [c for c in cands if c[3] > c[2]]
    if land: out["top"] = max(land, key=lambda c: c[2] * c[3])
    if port: out["left"] = max(port, key=lambda c: c[2] * c[3])
    # The gallery layout is fixed on the wall (measured on s1 at 1080w): left = top + offset, scaled by top width.
    LAY = (-192 / 212, 323 / 212, 159 / 212, 210 / 212)
    if "top" in out:
        x, y, w, h = out["top"]; k = w
        exp = (x + LAY[0] * k, y + LAY[1] * k, LAY[2] * k, LAY[3] * k)
        got = out.get("left")
        if got is None or abs(got[0] - exp[0]) > 0.12 * k or abs(got[1] - exp[1]) > 0.12 * k:
            out["left"] = exp  # occluded or a wrong frame matched: use the layout
    return out


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("inp"); ap.add_argument("out"); ap.add_argument("--img", action="append", required=True)
    ap.add_argument("--ref", type=int, default=0); ap.add_argument("--debug"); ap.add_argument("--inset", type=float, default=3.0)
    a = ap.parse_args()
    imgs = {k: cv2.imread(v) for k, v in (s.split("=", 1) for s in a.img)}
    pr = subprocess.run(["ffprobe", "-v", "error", "-select_streams", "v:0", "-show_entries", "stream=width,height,r_frame_rate",
                         "-of", "csv=p=0", a.inp], capture_output=True, text=True).stdout.strip().split(",")
    W, H, fps = int(pr[0]), int(pr[1]), pr[2]
    cap = cv2.VideoCapture(a.inp); cap.set(cv2.CAP_PROP_POS_FRAMES, a.ref); ok, ref = cap.read(); cap.release()
    rects = find_frames(ref)
    print("frames found:", {k: [round(v) for v in r] for k, r in rects.items()})
    if not rects:
        subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", a.inp, "-c", "copy", a.out]); return
    # tracking patch: bounding box of all found frames, padded
    xs = [r[0] for r in rects.values()] + [r[0] + r[2] for r in rects.values()]
    ys = [r[1] for r in rects.values()] + [r[1] + r[3] for r in rects.values()]
    pad = 0.04 * W
    bx0, by0 = int(max(min(xs) - pad, 0)), int(max(min(ys) - pad, 0))
    bx1, by1 = int(min(max(xs) + pad, W)), int(min(max(ys) + pad, H))
    gref = cv2.cvtColor(ref[by0:by1, bx0:bx1], cv2.COLOR_BGR2GRAY).astype(np.float32)
    win = cv2.createHanningWindow(gref.shape[::-1], cv2.CV_32F)
    # pre-render each poster into its rect (inside the border), softened to the footage
    layers = []
    for k, (x, y, w, h) in rects.items():
        if k not in imgs: continue
        ins = a.inset * W / 720
        x0, y0, x1, y1 = x + ins, y + ins, x + w - ins, y + h - ins
        im = cv2.resize(imgs[k], (int(round(x1 - x0)), int(round(y1 - y0))), interpolation=cv2.INTER_AREA)
        im = cv2.GaussianBlur(im, (0, 0), 0.9 * W / 1080)
        # daylight on paper: the print sits in the same room light as the linen it replaces
        lin = ref[int(y0):int(y1), int(x0):int(x1)].astype(np.float32).mean(axis=(0, 1))
        im = np.clip(im.astype(np.float32) * (lin / 235.0) ** 0.35 + 6, 0, 255)
        layers.append((x0, y0, im))
    dev = torch.device("cuda"); rvm = torch.jit.load(RVM, map_location=dev).eval(); rec = [None] * 4
    dec = subprocess.Popen(["ffmpeg", "-v", "error", "-i", a.inp, "-an", "-f", "rawvideo", "-pix_fmt", "bgr24", "-"],
                           stdout=subprocess.PIPE)
    enc = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "bgr24", "-s", f"{W}x{H}", "-r", fps,
                            "-i", "-", "-c:v", "libx264", "-crf", "12", "-preset", "medium", "-pix_fmt", "yuv420p", a.out],
                           stdin=subprocess.PIPE)
    n, sh = 0, np.zeros(2)
    with torch.inference_mode():
        while True:
            buf = dec.stdout.read(W * H * 3)
            if len(buf) < W * H * 3: break
            fr = np.frombuffer(buf, np.uint8).reshape(H, W, 3).copy()
            g = cv2.cvtColor(fr[by0:by1, bx0:bx1], cv2.COLOR_BGR2GRAY).astype(np.float32)
            (dx, dy), resp = cv2.phaseCorrelate(gref, g, win)
            if resp > 0.05: sh = 0.5 * sh + 0.5 * np.array([dx, dy])  # light smoothing, ignore bad matches
            src = torch.from_numpy(fr[:, :, ::-1].copy()).to(dev).permute(2, 0, 1).float().div(255)[None]
            _, pha, *rec = rvm(src, *rec, 0.25)
            al = pha[0, 0].cpu().numpy()
            for x0, y0, im in layers:
                M = np.float32([[1, 0, x0 + sh[0]], [0, 1, y0 + sh[1]]])
                warped = cv2.warpAffine(im, M, (W, H), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_CONSTANT, borderValue=0)
                m = cv2.warpAffine(np.ones(im.shape[:2], np.float32), M, (W, H), flags=cv2.INTER_LINEAR)
                m = (m * (1 - al))[:, :, None]
                fr = (fr * (1 - m) + warped * m).astype(np.uint8)
            if a.debug and n == a.ref: cv2.imwrite(a.debug, fr)
            enc.stdin.write(fr.tobytes()); n += 1
    enc.stdin.close(); enc.wait(); print(f"{n} frames -> {a.out}")


if __name__ == "__main__":
    main()
