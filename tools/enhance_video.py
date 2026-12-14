"""Enhance low-quality phone footage: denoise + upscale (Real-ESRGAN general v3) + optional face restore (GFPGAN 1.4).

Usage (venv-gpu):
  python tools/enhance_video.py IN.mp4 OUT.mp4 [--dn 0.5] [--face 0.0-1.0] [--w 1080 --h 1920]
                                 [--ss 7 --t 2] [--grain 0.0] [--transpose 1]
--dn    denoise strength 0..1 (blends realesr-general-x4v3 with its -wdn variant; 1 = strongest denoise)
--face  GFPGAN blend on detected faces (0 = off). 0.3-0.5 keeps the real face; 1.0 looks plastic. Flicker risk on video.
--grain add fine luma grain after upscaling so skin does not look waxy (0.0-0.03)
Output is video only (lossless-ish x264 crf 12); mux audio later. Weights: $STUDIO_TOOLBOX/models/sr/.
"""
import argparse, os, subprocess, sys
import numpy as np, torch, cv2
TOOLBOX = os.environ.get("STUDIO_TOOLBOX") or os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), ".toolbox")

W = os.path.join(TOOLBOX, "models", "sr")


def load(name, half=True):
    from spandrel import ModelLoader
    m = ModelLoader().load_from_file(os.path.join(W, name)).cuda().eval()
    return m.half() if half else m


def interp_models(a, b, alpha):
    """Weight interpolation (DNI) between two models of the same arch."""
    sa, sb = a.model.state_dict(), b.model.state_dict()
    a.model.load_state_dict({k: sa[k] * (1 - alpha) + sb[k] * alpha for k in sa})
    return a


@torch.no_grad()
def sr(model, img_bgr):
    t = torch.from_numpy(img_bgr[:, :, ::-1].copy()).permute(2, 0, 1).unsqueeze(0).cuda().half() / 255.0
    o = model(t).clamp(0, 1)
    return (o[0].permute(1, 2, 0).float().cpu().numpy()[:, :, ::-1] * 255.0).round().astype(np.uint8)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("inp"); ap.add_argument("out")
    ap.add_argument("--dn", type=float, default=0.5); ap.add_argument("--face", type=float, default=0.0)
    ap.add_argument("--w", type=int, default=1080); ap.add_argument("--h", type=int, default=1920)
    ap.add_argument("--ss", type=float); ap.add_argument("--t", type=float)
    ap.add_argument("--grain", type=float, default=0.0); ap.add_argument("--transpose", type=int)
    ap.add_argument("--fps", type=float, help="resample frame rate before upscaling (e.g. 30)")
    a = ap.parse_args()

    m = interp_models(load("realesr-general-x4v3.pth"), load("realesr-general-wdn-x4v3.pth"), a.dn)
    face = None
    if a.face > 0:
        face = load("GFPGANv1.4.pth", half=False)
        det = cv2.FaceDetectorYN.create(os.path.join(TOOLBOX, "models", "face_detection_yunet_2023mar.onnx"), "", (320, 320), 0.7)

    pre = ["ffmpeg", "-v", "error"] + (["-ss", str(a.ss)] if a.ss is not None else []) + ["-i", a.inp] + \
          (["-t", str(a.t)] if a.t is not None else [])
    vf = [f"transpose={a.transpose}"] if a.transpose is not None else []
    if a.fps: vf.append(f"fps={a.fps:g}")
    probe = subprocess.run(["ffprobe", "-v", "error", "-select_streams", "v:0", "-show_entries", "stream=width,height,r_frame_rate",
                            "-of", "csv=p=0", a.inp], capture_output=True, text=True).stdout.strip().split(",")
    iw, ih, fps = int(probe[0]), int(probe[1]), probe[2]
    if a.transpose is not None:
        iw, ih = ih, iw
    if a.fps: fps = f"{a.fps:g}"
    dec = subprocess.Popen(pre + (["-vf", ",".join(vf)] if vf else []) + ["-f", "rawvideo", "-pix_fmt", "bgr24", "-"],
                           stdout=subprocess.PIPE)
    enc = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "bgr24", "-s", f"{a.w}x{a.h}",
                            "-r", fps, "-i", "-", "-c:v", "libx264", "-crf", "12", "-preset", "medium",
                            "-pix_fmt", "yuv420p", a.out], stdin=subprocess.PIPE)
    rng = np.random.default_rng(7)
    n = 0
    while True:
        buf = dec.stdout.read(iw * ih * 3)
        if len(buf) < iw * ih * 3:
            break
        fr = np.frombuffer(buf, np.uint8).reshape(ih, iw, 3)
        up = sr(m, fr)  # 4x
        if face is not None:
            up = restore_faces(face, det, fr, up, a.face)
        out = cv2.resize(up, (a.w, a.h), interpolation=cv2.INTER_AREA)
        if a.grain > 0:  # seeded by frame number -> deterministic
            g = np.random.default_rng(1000 + n).normal(0, 255 * a.grain, out.shape[:2]).astype(np.float32)
            out = np.clip(out.astype(np.float32) + g[:, :, None], 0, 255).astype(np.uint8)
        enc.stdin.write(out.tobytes()); n += 1
    enc.stdin.close(); enc.wait(); dec.wait()
    print(f"{n} frames -> {a.out}")


@torch.no_grad()
def restore_faces(gfp, det, small, up, blend):
    """Detect faces on the small frame, restore a 512 crop of the upscaled frame, feather it back."""
    h, w = small.shape[:2]; s = up.shape[0] / h
    det.setInputSize((w, h))
    _, faces = det.detect(small)
    if faces is None:
        return up
    for f in faces:
        x, y, fw, fh = f[:4]
        cx, cy, side = (x + fw / 2) * s, (y + fh / 2) * s, max(fw, fh) * s * 1.8
        x0, y0 = int(max(cx - side / 2, 0)), int(max(cy - side / 2, 0))
        x1, y1 = int(min(cx + side / 2, up.shape[1])), int(min(cy + side / 2, up.shape[0]))
        crop = up[y0:y1, x0:x1]
        if crop.size == 0:
            continue
        c512 = cv2.resize(crop, (512, 512), interpolation=cv2.INTER_AREA)
        t = torch.from_numpy(c512[:, :, ::-1].copy()).permute(2, 0, 1).unsqueeze(0).cuda().float() / 255.0
        o = gfp((t - 0.5) / 0.5)
        o = o[0] if isinstance(o, (tuple, list)) else o
        o = ((o.clamp(-1, 1) + 1) / 2)[0].permute(1, 2, 0).float().cpu().numpy()[:, :, ::-1] * 255.0
        rest = cv2.resize(o.astype(np.uint8), (x1 - x0, y1 - y0), interpolation=cv2.INTER_CUBIC)
        mask = np.zeros((y1 - y0, x1 - x0), np.float32)
        cv2.ellipse(mask, ((x1 - x0) // 2, (y1 - y0) // 2), (int((x1 - x0) * 0.36), int((y1 - y0) * 0.44)), 0, 0, 360, 1, -1)
        mask = cv2.GaussianBlur(mask, (0, 0), (x1 - x0) * 0.06)[:, :, None] * blend
        up[y0:y1, x0:x1] = (crop * (1 - mask) + rest * mask).astype(np.uint8)
    return up


if __name__ == "__main__":
    main()
