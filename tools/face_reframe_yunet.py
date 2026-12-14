"""
Face-aware 16:9 -> 9:16 reframing with OpenCV YuNet (cv2.FaceDetectorYN) + EMA-smoothed crop window.

Per frame: detect the largest face, smooth its centre-x with an EMA (--smooth), keep the
crop window inside the frame, crop a (H*9/16)-wide vertical slice, and encode it.
Falls back to the last known centre if no face is found.

Usage:
  python face_reframe_yunet.py IN.mp4 OUT.mp4 --model D:\\...\\face_detection_yunet_2023mar.onnx
      [--smooth 0.85] [--max-seconds 0] [--score 0.8] [--out-width 1080]
Model: https://github.com/opencv/opencv_zoo/raw/main/models/face_detection_yunet/face_detection_yunet_2023mar.onnx
(Apache-2.0). Needs cv2 (opencv-python) + ffmpeg. CPU-only, no GPU needed.
"""
import argparse
import json
import subprocess
import time

import cv2
import numpy as np
import os
TOOLBOX = os.environ.get("STUDIO_TOOLBOX") or os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), ".toolbox")


def probe(path):
    out = subprocess.check_output(["ffprobe", "-v", "error", "-select_streams", "v:0",
                                   "-show_entries", "stream=width,height,r_frame_rate",
                                   "-of", "json", path])
    s = json.loads(out)["streams"][0]
    n, d = s["r_frame_rate"].split("/")
    return int(s["width"]), int(s["height"]), float(n) / float(d)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("inp")
    ap.add_argument("out")
    ap.add_argument("--model", default=os.path.join(TOOLBOX, "models", "face_detection_yunet_2023mar.onnx"))
    ap.add_argument("--smooth", type=float, default=0.85)
    ap.add_argument("--score", type=float, default=0.8)
    ap.add_argument("--max-seconds", type=float, default=0)
    ap.add_argument("--out-width", type=int, default=1080)
    a = ap.parse_args()

    w, h, fps = probe(a.inp)
    cw = int(round(h * 9 / 16))  # crop width for 9:16 at full height
    cw -= cw % 2
    out_h = int(round(a.out_width * 16 / 9))
    det = cv2.FaceDetectorYN.create(a.model, "", (w, h), a.score, 0.3, 5000)

    dec_cmd = ["ffmpeg", "-v", "error", "-i", a.inp]
    if a.max_seconds:
        dec_cmd += ["-t", str(a.max_seconds)]
    dec_cmd += ["-an", "-f", "rawvideo", "-pix_fmt", "bgr24", "-"]
    enc_cmd = ["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "bgr24",
               "-s", f"{cw}x{h}", "-r", f"{fps}", "-i", "-",
               "-vf", f"scale={a.out_width}:{out_h}", "-c:v", "libx264", "-crf", "18",
               "-pix_fmt", "yuv420p", a.out]
    dec = subprocess.Popen(dec_cmd, stdout=subprocess.PIPE)
    enc = subprocess.Popen(enc_cmd, stdin=subprocess.PIPE)

    fsize = w * h * 3
    cx_s = None
    n, found = 0, 0
    t0 = time.time()
    while True:
        buf = dec.stdout.read(fsize)
        if len(buf) < fsize:
            break
        frame = np.frombuffer(buf, np.uint8).reshape(h, w, 3)
        det.setInputSize((w, h))
        _, faces = det.detect(frame)
        if faces is not None and len(faces):
            f = faces[np.argmax(faces[:, 2] * faces[:, 3])]
            cx = f[0] + f[2] / 2
            found += 1
            cx_s = cx if cx_s is None else a.smooth * cx_s + (1 - a.smooth) * cx
        elif cx_s is None:
            cx_s = w / 2
        x0 = int(round(cx_s - cw / 2))
        x0 = max(0, min(w - cw, x0))
        crop = frame[:, x0:x0 + cw]
        enc.stdin.write(np.ascontiguousarray(crop).tobytes())
        n += 1
    dt = time.time() - t0
    dec.stdout.close()
    enc.stdin.close()
    enc.wait()
    dec.wait()
    print(f"frames={n} face_hits={found} ({100 * found / max(n, 1):.0f}%) "
          f"in={w}x{h} out={a.out_width}x{out_h} time={dt:.2f}s sec_per_frame={dt / max(n, 1):.4f}")


if __name__ == "__main__":
    main()
