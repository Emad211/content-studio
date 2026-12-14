"""Track one object through a video with SAM 2.1 (transformers) -> soft mask video (gray, lossless FFV1 .mkv).

Usage (venv-gpu):
  python tools/sam2_track.py IN.mp4 OUT.mkv --auto-screen            # monitor: box from the glowing screen, grown to the bezel
  python tools/sam2_track.py IN.mp4 OUT.mkv --box 0.55,0.5,1,1 [--point 0.8,0.75] [--frame 0]   # normalised coords
  [--model facebook/sam2.1-hiera-base-plus] [--work 720]  (frames are segmented at --work px wide, mask upsampled)
Prompt is given on --frame and propagated forward and backward. Weights cache: $STUDIO_TOOLBOX/hf-cache.
"""
import argparse, os, subprocess
os.environ.setdefault("HF_HOME", os.path.join(TOOLBOX, "hf-cache"))
import numpy as np, torch, cv2
TOOLBOX = os.environ.get("STUDIO_TOOLBOX") or os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), ".toolbox")


def read_frames(path, w):
    pr = subprocess.run(["ffprobe", "-v", "error", "-select_streams", "v:0", "-show_entries", "stream=width,height,r_frame_rate",
                         "-of", "csv=p=0", path], capture_output=True, text=True).stdout.strip().split(",")
    W, H, fps = int(pr[0]), int(pr[1]), pr[2]
    h = int(round(H * w / W / 2) * 2)
    raw = subprocess.run(["ffmpeg", "-v", "error", "-i", path, "-an", "-vf", f"scale={w}:{h}", "-f", "rawvideo",
                          "-pix_fmt", "rgb24", "-"], capture_output=True).stdout
    fr = np.frombuffer(raw, np.uint8).reshape(-1, h, w, 3)
    return fr, W, H, fps


def auto_screen_box(rgb):
    s = rgb.astype(np.int16); r, g, b = s[..., 0], s[..., 1], s[..., 2]
    m = ((b > r + 25) & (b > 70)).astype(np.uint8)
    m = cv2.morphologyEx(m, cv2.MORPH_CLOSE, np.ones((15, 15), np.uint8))
    n, lab, st, cen = cv2.connectedComponentsWithStats(m)
    i = 1 + int(np.argmax(st[1:, cv2.CC_STAT_AREA]))
    x, y, w, h = st[i, :4]
    H, W = m.shape
    box = [max(0, x - 0.04 * w), max(0, y - 0.14 * h), min(W - 1, x + w * 1.04), min(H - 1, y + h * 1.03)]
    pt = cen[i]
    return box, pt


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("inp"); ap.add_argument("out")
    ap.add_argument("--auto-screen", action="store_true"); ap.add_argument("--box"); ap.add_argument("--point", action="append")
    ap.add_argument("--neg", action="append", help="negative point x,y (normalised)")
    ap.add_argument("--frame", type=int, default=0); ap.add_argument("--work", type=int, default=720)
    ap.add_argument("--model", default="facebook/sam2.1-hiera-base-plus")
    a = ap.parse_args()
    from transformers import Sam2VideoModel, Sam2VideoProcessor
    frames, W, H, fps = read_frames(a.inp, a.work)
    n, h, w = frames.shape[:3]
    dev = "cuda"
    model = Sam2VideoModel.from_pretrained(a.model).to(dev, dtype=torch.bfloat16)
    proc = Sam2VideoProcessor.from_pretrained(a.model)
    sess = proc.init_video_session(video=list(frames), inference_device=dev, video_storage_device="cpu",
                                   processing_device="cpu", dtype=torch.bfloat16)
    if a.auto_screen:
        box, pt = auto_screen_box(frames[a.frame]); pts = [list(map(float, pt))]
    else:
        box = [float(v) * (w if i % 2 == 0 else h) for i, v in enumerate(a.box.split(","))] if a.box else None
        pts = [[float(p.split(",")[0]) * w, float(p.split(",")[1]) * h] for p in (a.point or [])]
    labels = [1] * len(pts)
    for p in a.neg or []:
        pts.append([float(p.split(",")[0]) * w, float(p.split(",")[1]) * h]); labels.append(0)
    kw = dict(inference_session=sess, frame_idx=a.frame, obj_ids=1)
    if box is not None: kw["input_boxes"] = [[box]]
    if pts: kw["input_points"] = [[pts]]; kw["input_labels"] = [[labels]]
    proc.add_inputs_to_inference_session(**kw)
    model(inference_session=sess, frame_idx=a.frame)
    masks = {}
    for rev in (False, True):
        for o in model.propagate_in_video_iterator(sess, reverse=rev):
            m = proc.post_process_masks([o.pred_masks], original_sizes=[[h, w]], binarize=False)[0]
            masks[o.frame_idx] = torch.sigmoid(m[0, 0].float()).cpu().numpy()
    enc = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "gray", "-s", f"{W}x{H}", "-r", fps,
                            "-i", "-", "-c:v", "ffv1", a.out], stdin=subprocess.PIPE)
    cover = []
    for i in range(n):
        m = masks.get(i, np.zeros((h, w), np.float32))
        cover.append(float((m > 0.5).mean()))
        enc.stdin.write((cv2.resize(m, (W, H), interpolation=cv2.INTER_CUBIC).clip(0, 1) * 255).astype(np.uint8).tobytes())
    enc.stdin.close(); enc.wait()
    print(f"{n} frames, box={[round(v) for v in box] if box else None}, mask cover min/mean/max "
          f"{min(cover):.3f}/{np.mean(cover):.3f}/{max(cover):.3f} -> {a.out}")


if __name__ == "__main__":
    main()
