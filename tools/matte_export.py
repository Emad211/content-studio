"""Person matte (RVM) -> gray FFV1 .mkv, and optionally a VP9-alpha cutout .webm (for text-behind-subject in HyperFrames).

Usage (venv-gpu): python tools/matte_export.py MATTE_SRC.mp4 OUT_matte.mkv [--cutout PLATE.mp4 OUT_cutout.webm]
MATTE_SRC is the clip RVM reads (use the un-graded *_wall.mp4: daylight gives a cleaner matte); PLATE is the graded
clip whose pixels form the cutout (same geometry and frame count).
"""
import argparse, subprocess
import numpy as np, torch, torch.nn.functional as F
import os
TOOLBOX = os.environ.get("STUDIO_TOOLBOX") or os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), ".toolbox")

RVM = os.path.join(TOOLBOX, "models", "rvm_mobilenetv3_fp32.torchscript")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("src"); ap.add_argument("out"); ap.add_argument("--cutout", nargs=2)
    ap.add_argument("--choke", type=float, default=0.06)
    a = ap.parse_args()
    pr = subprocess.run(["ffprobe", "-v", "error", "-select_streams", "v:0", "-show_entries", "stream=width,height,r_frame_rate",
                         "-of", "csv=p=0", a.src], capture_output=True, text=True).stdout.strip().split(",")
    W, H, fps = int(pr[0]), int(pr[1]), pr[2]
    dev = torch.device("cuda"); rvm = torch.jit.load(RVM, map_location=dev).eval(); rec = [None] * 4; prev = None
    dec = subprocess.Popen(["ffmpeg", "-v", "error", "-i", a.src, "-an", "-f", "rawvideo", "-pix_fmt", "rgb24", "-"], stdout=subprocess.PIPE)
    enc = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "gray", "-s", f"{W}x{H}", "-r", fps,
                            "-i", "-", "-c:v", "ffv1", a.out], stdin=subprocess.PIPE)
    n = 0
    with torch.inference_mode():
        while True:
            b = dec.stdout.read(W * H * 3)
            if len(b) < W * H * 3: break
            src = torch.frombuffer(bytearray(b), dtype=torch.uint8).to(dev).view(H, W, 3).permute(2, 0, 1).float().div(255)[None]
            _, pha, *rec = rvm(src, *rec, 0.25)
            al = ((pha[0, 0] - a.choke) / (1 - 2 * a.choke)).clamp(0, 1)
            al = 0.4 * prev + 0.6 * al if prev is not None else al; prev = al
            enc.stdin.write((al * 255).byte().cpu().numpy().tobytes()); n += 1
    enc.stdin.close(); enc.wait(); dec.wait()
    print(f"{n} frames -> {a.out}")
    if a.cutout:
        plate, webm = a.cutout
        subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", plate, "-i", a.out, "-filter_complex",
                        "[1:v]format=gray[m];[0:v][m]alphamerge,format=yuva420p[v]", "-map", "[v]", "-an",
                        "-c:v", "libvpx-vp9", "-pix_fmt", "yuva420p", "-b:v", "6M", "-auto-alt-ref", "0", "-row-mt", "1",
                        "-deadline", "good", "-cpu-used", "4", webm], check=True)
        print(f"cutout -> {webm}")


if __name__ == "__main__":
    main()
